from flask_sqlalchemy import SQLAlchemy
from flask import session
from datetime import datetime, timedelta
import json


db = SQLAlchemy()

class SensorData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, nullable=False)  
    moisture = db.Column(db.Integer, nullable=False)

class PumpData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, nullable=False) 
    moisture_before = db.Column(db.Integer, nullable=False)
    moisture_after = db.Column(db.Integer, nullable=False)   
    runtime = db.Column(db.Integer, nullable=False)
    treshold = db.Column(db.Integer, nullable=False)


def get_timestamps_sensor():
    timestamps = [m.timestamp.strftime('%Y-%m-%d %H:%M') for m in SensorData.query.order_by(SensorData.timestamp).all()]
    return timestamps

def get_X_timestamps_sensor(x):
    timestamps = [m.timestamp.strftime('%Y-%m-%d %H:%M') for m in SensorData.query.order_by(SensorData.timestamp.desc()).limit(x).all()]    
    return list(reversed(timestamps))

def get_X_sensor_entries(x):
    entries = SensorData.query.order_by(SensorData.timestamp.desc()).limit(x).all()   
    return entries

def get_latest_sensor_entry():
    last = db.session.query(SensorData).order_by(SensorData.timestamp.desc()).first()
    return last

def get_moistures():
    moistures = [m.moisture for m in SensorData.query.order_by(SensorData.timestamp).all()]
    return moistures

def get_X_moistures(x):
    moistures = [m.moisture for m in SensorData.query.order_by(SensorData.timestamp.desc()).limit(x).all()]
    return list(reversed(moistures))

def get_latest_pump_entry():
    last = db.session.query(PumpData).order_by(PumpData.timestamp.desc()).first()
    return last

def db_get_first_pump():
    return db.session.query(PumpData).first()

def db_get_last_X_pump(num):
    return db.session.query(PumpData).order_by(PumpData.timestamp.desc()).limit(num).all()


def add_moisture(payload):
    data = json.loads(payload)
    moist = data["moisture"]
    meas_time = datetime.strptime(data["measure_time"], "%Y-%m-%d %H:%M")
    meas_time += timedelta(hours=2)

    new_data = SensorData(timestamp=meas_time, moisture=moist)
    db.session.add(new_data)
    print("added")
    db.session.commit()

def add_pump(payload):
    data = json.loads(payload)
    moist_bfr = data["moisture_bfr"]
    moist_aft = data["moisture_aft"]
    pump_time = datetime.strptime(data["pump_time"], "%Y-%m-%d %H:%M")
    pump_time += timedelta(hours=2)
    pump_runtime = data["runtime"]
    pump_tresh = data["treshold"]

    new_data = PumpData(timestamp=pump_time, moisture_before=moist_bfr, moisture_after=moist_aft, runtime=pump_runtime, treshold=pump_tresh)
    db.session.add(new_data)
    print("added pump")
    db.session.commit()


def save_settings(payload, settings):
    data = json.loads(payload)
    runtime = data["runtime"]
    treshold = data["treshold"]
    interval = data["interval"]
    settings["runtime"] = runtime
    settings["treshold"] = treshold
    settings["interval"] = interval



