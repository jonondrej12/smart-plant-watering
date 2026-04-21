from machine import Pin
import time, network, ntptime
from umqtt.simple import MQTTClient
from machine import ADC
import ujson as json
from machine import RTC

rele_pin = Pin(0, Pin.OUT)    
sensor = ADC(26)

maxAnalog = 3440  # suchý senzor (ve vzduchu)
minAnalog = 1270    # mokrý senzor (ve vodě)

#doba behu, uroven vlhkosti pro spusteni a interval kontroly
pump_runtime = 0
pump_treshold = 0
check_interval = 0
pump_set = False

last_time_checked = 0

#WIFI NAZEV A HESLO 
ssid = "moto"
password = "heslosilne12345"

def turn_pump_off():
    rele_pin.value(1)
    print("Turn OFF")

turn_pump_off()

# Připojení k WiFi
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(ssid, password)
while not wlan.isconnected():
    print("Waiting for connection.")
    time.sleep(1)
print("Connected.")

# MQTT připojení
server = 'broker.emqx.io'
port = 1883
client_id = "RaspberryPiPico"
client = MQTTClient(client_id, server, port)
client.connect()
TOPIC1 = 'nsi/jonondre/moisture'
TOPIC2 = 'nsi/jonondre/pump'
TOPIC3 = 'nsi/jonondre/pump_set'

ntptime.settime()
rtc = RTC()

def read_sensor():
    meas_time = rtc.datetime()
    meas_time = formatTimestamp(meas_time)
    print("********************")  
    # Načti analogovou hodnotu (0–65535)
    raw_value = sensor.read_u16()
    
    # Zmenši rozsah (Arduino má rozsah 0–1023)
    analog_value = raw_value >> 4  # = raw_value // 16
    
    # Přepočet na % vlhkosti
    moisture = int((maxAnalog - analog_value) * 100 / (maxAnalog - minAnalog))
    moisture = max(0, min(100, moisture))  # omezíme na 0–100 %
    print("Vlhkost půdy:", moisture, "%")
    return moisture, meas_time

def publish_sensor_data(moisture, meas_time):
    MESSAGE = json.dumps({"moisture": moisture, "measure_time": meas_time})
    client.publish(TOPIC1, MESSAGE, qos=0)
    
def publish_pump_data(moist, moist_aft, pump_time):
    MESSAGE = json.dumps({"moisture_bfr": moist, "moisture_aft": moist_aft, "pump_time": pump_time, "runtime": pump_runtime, "treshold": pump_treshold})
    print("pump data")
    client.publish(TOPIC2, MESSAGE, qos=0)

def formatTimestamp(dt):
    return "{:04d}-{:02d}-{:02d} {:02d}:{:02d}".format(
        dt[0], dt[1], dt[2], dt[4], dt[5]
    )

def turn_pump_on():
    pump_time = rtc.datetime()
    pump_time = formatTimestamp(pump_time)
    rele_pin.value(0)
    time.sleep(pump_runtime)
    return pump_time

    
def use_sensor_and_pump():
    global last_time_checked
    moisture, meas_time = read_sensor()
    publish_sensor_data(moisture, meas_time)
    last_time_checked = time.time()
    if (moisture < pump_treshold):
        pump_time = turn_pump_on()
        moisture_after, _ = read_sensor()
        publish_pump_data(moisture, moisture_after, pump_time)
        turn_pump_off()


def command_callback(topic, msg):
    global pump_runtime, pump_treshold, check_interval, pump_set
    print("message recieved")
    if(topic.decode() == 'nsi/jonondre/setting'):
        message = json.loads(msg.decode())
        if("runtime" in message and message["runtime"] != ""):
            pump_runtime = message["runtime"]
            print("runtime: ", pump_runtime)
        if("treshold" in message and message["treshold"] != ""):
            pump_treshold = message["treshold"]
            print("treshold: ", pump_treshold)
        if("interval" in message and message["interval"] != ""):
            check_interval = message["interval"]
            print("interval: ", check_interval)
        pump_set = True
        MESSAGE = json.dumps({"runtime": pump_runtime, "treshold": pump_treshold, "interval": check_interval})
        client.publish(TOPIC3, MESSAGE, qos=0)
            

client.set_callback(command_callback)
client.subscribe('nsi/jonondre/setting')  
    
# cyklus kontroly
while True:
    client.check_msg()
    if pump_set and (last_time_checked == 0 or (time.time() - last_time_checked) >= check_interval):
        use_sensor_and_pump()
    time.sleep(1)
    