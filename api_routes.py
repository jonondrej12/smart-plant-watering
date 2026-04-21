from flask import Blueprint, request, render_template, redirect, url_for, flash
from datetime import datetime

from models import *
from shared import settings

api = Blueprint('api', __name__, url_prefix='/api')



#ukázání x poslednich hodnot senzoru
@api.route('/show_sensor', methods=['POST'])
def show_sensor():
    count = request.form.get("meas_count")
    if count and count.strip().isdigit():
        count = int(count)
        labels=get_X_timestamps_sensor(count)
        values=get_X_moistures(count)
    else:
        labels=get_timestamps_sensor()
        values=get_moistures()
    last10 = None
    if (db_get_first_pump() is not None):
        last10 = db_get_last_X_pump(10)
    return render_template('base.html', labels=labels, values=values, data=last10, settings=settings)

#odstranění poslední vlhkosti
@api.route('/delete_sensor', methods=['POST'])
def delete_sensor():
    latest_entry = get_latest_sensor_entry()
    if latest_entry:
        db.session.delete(latest_entry)
        flash("Záznam odstraňen")
        db.session.commit()
    return reload()

#odstranění posledních x hodnot vlhkosti
@api.route('/delete_sensor_x', methods=['POST'])
def delete_sensor_x():
    count = request.form.get("del_count")
    if count and count.strip().isdigit():
        count = int(count)
        entries = get_X_sensor_entries(count)
        for entry in entries:
            db.session.delete(entry)
        db.session.commit()
        if entries:
            flash("Záznamy odstraňeny")
    return reload()

#odstranění konkrétní hodnoty senzoru podle datetime
@api.route('/delete_sensor_entry', methods=['POST'])
def delete_sensor_entry():
    timestamp = request.form.get("datetime")
    if timestamp:
        timestamp_dt = datetime.strptime(timestamp, "%Y-%m-%dT%H:%M")
        results = SensorData.query.filter(SensorData.timestamp == timestamp_dt).all()
        if results:
            for result in results:
                db.session.delete(result)
                flash("Záznam odstraňen")
            db.session.commit()
        else:
            flash("Záznam nenalezen")
    else:
        flash("Neplatný vstup!")
    return reload()

#přidání nového záznamu ze senzoru
@api.route('/add_sensor', methods=['POST'])
def add_sensor():
    timestamp = request.form.get("timestamp")
    if timestamp:
        timestamp_dt = datetime.strptime(timestamp, "%Y-%m-%dT%H:%M")
        moist = request.form.get("moisture")
        if timestamp_dt and moist and moist.strip().isdigit():
            moist = int(moist)
            if moist >= 0 and moist <= 100:
                new_data = SensorData(timestamp=timestamp_dt, moisture=moist)
                db.session.add(new_data)
                db.session.commit()
                flash("Nový záznam přidán")
            else:
                flash("Vlhkost musí být v rozsahu 0-100!")
        else:
            flash("Vlhkost musí být v rozsahu 0-100!")
    else:
        flash("Neplatný vstup!")
    return reload()


#ukázání x poslednich hodnot z pumpy
@api.route('/show_pump', methods=['POST'])
def show_pump():
    count = request.form.get("count")
    if count and count.strip().isdigit():
        count = int(count)
        lastX=db_get_last_X_pump(count)
    else:
        lastX = None
        if (db_get_first_pump() is not None):
            lastX = db_get_last_X_pump(10)
    labels=get_timestamps_sensor()
    values=get_moistures()
    return render_template('base.html', labels=labels, values=values, data=lastX, settings=settings)

#odstranění poslední pumpy
@api.route('/delete_pump', methods=['POST'])
def delete_pump():
    latest_entry = get_latest_pump_entry()
    if latest_entry:
        db.session.delete(latest_entry)
        flash("Záznam odstraňen")
        db.session.commit()
    return reload()

#odstranění posledních x hodnot pumpy
@api.route('/delete_pump_x', methods=['POST'])
def delete_pump_x():
    count = request.form.get("del_count")
    if count and count.strip().isdigit():
        count = int(count)
        entries = db_get_last_X_pump(count)
        for entry in entries:
            db.session.delete(entry)
        db.session.commit()
        if entries:
            flash("Záznamy odstraňeny")
    return reload()

#odstranění konkrétní hodnoty pumpy podle id
@api.route('/delete_pump_entry', methods=['POST'])
def delete_pump_entry():
    entry_id = request.form.get("entry_id")
    if entry_id and entry_id.strip().isdigit():
        entry_id = int(entry_id)
        result = PumpData.query.get(entry_id)
        if result:
            db.session.delete(result)
            flash("Záznam odstraňen")
            db.session.commit()
        else:
            flash("Záznam nenalezen")
    else:
        flash("Neplatný vstup!")
    return reload()

#přidání nového záznamu z pumpy
@api.route('/add_pump', methods=['POST'])
def add_pump():
    timestamp = request.form.get("timestamp")
    if timestamp:
        timestamp_dt = datetime.strptime(timestamp, "%Y-%m-%dT%H:%M")        
        moist_bef = request.form.get("moist_bef")
        moist_aft = request.form.get("moist_aft")
        runtime = request.form.get("runtime")
        treshold = request.form.get("treshold")
        if (moist_bef and moist_bef.strip().isdigit()) and (moist_aft and moist_aft.strip().isdigit()) and (runtime and runtime.strip().isdigit()) and (treshold and treshold.strip().isdigit()):
            moist_bef = int(moist_bef)
            moist_aft = int(moist_aft)
            runtime = int(runtime)
            treshold = int(treshold)
            print("tim: ", timestamp_dt)
            print("before: ", moist_bef)
            print("after: ", moist_aft)
            print("run: ", runtime)
            print("tresh: ", treshold)
            if 0 <= moist_bef <= 100 and 0 <= moist_aft <= 100 and 0 <= treshold <= 100:
                new_data = PumpData(timestamp=timestamp_dt, moisture_before=moist_bef, moisture_after=moist_aft, runtime=runtime, treshold=treshold)
                db.session.add(new_data)
                db.session.commit()
                flash("Nový záznam přidán")
            else:
                flash("Procenta musí být v rozsahu 0-100")
        else:
            flash("Neplatný vstup!")
    else:
        flash("Neplatné datum a čas!")
    return reload()


    


def reload():
    labels=get_timestamps_sensor()
    values=get_moistures()
    last10 = None
    if (db_get_first_pump() is not None):
        last10 = db_get_last_X_pump(10)
    return render_template('base.html', labels=labels, values=values, data=last10, settings=settings)

