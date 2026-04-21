from flask import Flask, render_template, flash, request, redirect, url_for
from datetime import datetime
from flask_mqtt import Mqtt

from api_routes import api
from models import *
import secrets
from shared import settings

DATA=[
  {"id": 1, "timestamp": "2025-01-01 00:00", "moisture": 45},
  {"id": 2, "timestamp": "2025-01-01 00:10", "moisture": 44},
  {"id": 3, "timestamp": "2025-01-01 00:20", "moisture": 43},
  {"id": 4, "timestamp": "2025-01-01 00:30", "moisture": 42},
  {"id": 5, "timestamp": "2025-01-01 00:40", "moisture": 41},
  {"id": 6, "timestamp": "2025-01-01 00:50", "moisture": 40},
  {"id": 7, "timestamp": "2025-01-01 01:00", "moisture": 39},
  {"id": 8, "timestamp": "2025-01-01 01:10", "moisture": 38},
  {"id": 9, "timestamp": "2025-01-01 01:20", "moisture": 37},
  {"id": 10, "timestamp": "2025-01-01 01:30", "moisture": 36},
  {"id": 11, "timestamp": "2025-01-01 01:40", "moisture": 35},
  {"id": 12, "timestamp": "2025-01-01 01:50", "moisture": 34},
  {"id": 13, "timestamp": "2025-01-01 02:00", "moisture": 42},
  {"id": 14, "timestamp": "2025-01-01 02:10", "moisture": 41},
  {"id": 15, "timestamp": "2025-01-01 02:20", "moisture": 40},
  {"id": 16, "timestamp": "2025-01-01 02:30", "moisture": 39},
  {"id": 17, "timestamp": "2025-01-01 02:40", "moisture": 38},
  {"id": 18, "timestamp": "2025-01-01 02:50", "moisture": 37},
  {"id": 19, "timestamp": "2025-01-01 03:00", "moisture": 36},
  {"id": 20, "timestamp": "2025-01-01 03:10", "moisture": 35},
  {"id": 21, "timestamp": "2025-01-01 03:20", "moisture": 34},
  {"id": 22, "timestamp": "2025-01-01 03:30", "moisture": 33},
  {"id": 23, "timestamp": "2025-01-01 03:40", "moisture": 32},
  {"id": 24, "timestamp": "2025-01-01 03:50", "moisture": 31},
  {"id": 25, "timestamp": "2025-01-01 04:00", "moisture": 39},
  {"id": 26, "timestamp": "2025-01-01 04:10", "moisture": 38},
  {"id": 27, "timestamp": "2025-01-01 04:20", "moisture": 37},
  {"id": 28, "timestamp": "2025-01-01 04:30", "moisture": 36},
  {"id": 29, "timestamp": "2025-01-01 04:40", "moisture": 35},
  {"id": 30, "timestamp": "2025-01-01 04:50", "moisture": 34}
]

DATA_PUMP=[
  {"id": 1, "timestamp": "2025-01-01 00:05", "moist-bef": 45, "moist-aft": 48, "runtime": 6, "treshold": 20},
  {"id": 2, "timestamp": "2025-01-01 08:15", "moist-bef": 43, "moist-aft": 46, "runtime": 7, "treshold": 20},
  {"id": 3, "timestamp": "2025-01-01 17:00", "moist-bef": 41, "moist-aft": 44, "runtime": 5, "treshold": 20},
  {"id": 4, "timestamp": "2025-01-02 02:45", "moist-bef": 39, "moist-aft": 42, "runtime": 6, "treshold": 20},
  {"id": 5, "timestamp": "2025-01-02 11:00", "moist-bef": 37, "moist-aft": 40, "runtime": 8, "treshold": 20},
  {"id": 6, "timestamp": "2025-01-02 20:30", "moist-bef": 35, "moist-aft": 38, "runtime": 7, "treshold": 20},
  {"id": 7, "timestamp": "2025-01-03 05:00", "moist-bef": 33, "moist-aft": 36, "runtime": 6, "treshold": 20},
  {"id": 8, "timestamp": "2025-01-03 13:15", "moist-bef": 31, "moist-aft": 34, "runtime": 5, "treshold": 20},
  {"id": 9, "timestamp": "2025-01-03 22:00", "moist-bef": 29, "moist-aft": 32, "runtime": 6, "treshold": 20},
  {"id": 10,"timestamp": "2025-01-04 06:30", "moist-bef": 27, "moist-aft": 30, "runtime": 7, "treshold": 20}
]

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
db.init_app(app)

app.config['MQTT_BROKER_URL'] = 'broker.emqx.io'
app.config['MQTT_BROKER_PORT'] = 1883
mqtt = Mqtt(app)

app.register_blueprint(api)


@mqtt.on_connect()
def handle_connect(client, userdata, flags, rc):
    mqtt.subscribe('nsi/jonondre/moisture')
    mqtt.subscribe('nsi/jonondre/pump')
    mqtt.subscribe('nsi/jonondre/pump_set')

@mqtt.on_message()
def handle_mqtt_message(client, userdata, message):
    data = dict(
        topic=message.topic,
        payload=message.payload.decode()
    )
    if(data["topic"] == "nsi/jonondre/moisture"):
        with app.app_context():
            add_moisture(data["payload"])
    if(data["topic"] == "nsi/jonondre/pump"):
        with app.app_context():
            add_pump(data["payload"])
    if(data["topic"] == "nsi/jonondre/pump_set"):
        with app.app_context():
            print("settings recieved")
            save_settings(data["payload"], settings)

@app.route('/')
def home():
    set_default_session()
    last10 = None
    if (db_get_first_pump() is not None):
        last10 = db_get_last_X_pump(10)
    return render_template('base.html', labels=get_timestamps_sensor(), values=get_moistures(), data=last10, settings=settings)

def set_default_session():
    if "runtime" not in session:
        session["runtime"] = 5
    if "treshold" not in session:
        session["treshold"] = 20
    if "interval" not in session:
        session["interval"] = 300

def add_moisture_data():
    if(db.session.query(SensorData).first() is None):
        for entry in DATA:
            timestamp_string = entry['timestamp']
            timestamp_datetime = datetime.strptime(timestamp_string, "%Y-%m-%d %H:%M")
            record = SensorData(timestamp=timestamp_datetime, moisture=entry['moisture'])
            db.session.add(record)
        db.session.commit()

def add_pump_data():
    if(db.session.query(PumpData).first() is None):
        for entry in DATA_PUMP:
            timestamp_string = entry['timestamp']
            timestamp_datetime = datetime.strptime(timestamp_string, "%Y-%m-%d %H:%M")
            moist_bef=entry['moist-bef']
            moist_aft=entry['moist-aft']
            runtime=entry['runtime']
            treshold=entry['treshold']
            record = PumpData(timestamp=timestamp_datetime, moisture_before=moist_bef, moisture_after=moist_aft, runtime=runtime, treshold=treshold)
            db.session.add(record)
        db.session.commit()


@app.route('/pump_setting', methods=['POST'])
def pump_setting():
    runtime = request.form.get("runtime")
    treshold = request.form.get("treshold")
    interval = request.form.get("interval")
    if(runtime and runtime.strip().isdigit()):
        runtime = int(runtime)
    else:
        runtime = ""
    if(treshold and treshold.strip().isdigit()):
        treshold = int(treshold)
        if treshold < 0 or treshold > 100:
            treshold = ""
    else:
        treshold = ""
    if(interval and interval.strip().isdigit()):
        interval = int(interval)
        if interval == 0:
            interval = ""
    else:
        interval = ""
    if runtime != "" and treshold != "" and interval != "":
        message = json.dumps({
            "runtime": runtime,
            "treshold": treshold,
            "interval": interval
        })
        mqtt.publish("nsi/jonondre/setting", message)
        flash("Nastavení odesláno")
    else:
        flash("Neplatné údaje")
    last10 = None
    if (db_get_first_pump() is not None):
        last10 = db_get_last_X_pump(10)
    return render_template('base.html', labels=get_timestamps_sensor(), values=get_moistures(), data=last10, settings=settings)



if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        #add_moisture_data()
        #add_pump_data()
    app.run(host='0.0.0.0', port='3000', debug=True, use_reloader=False)