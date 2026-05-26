import sqlite3
import datetime

DB_NAME = "health.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS daily_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        time TEXT,
        systolic INTEGER,
        diastolic INTEGER,
        sugar INTEGER,
        weight REAL,
        height REAL
    )
    """)
    conn.commit()
    conn.close()


def add_data(date, time_val, systolic, diastolic, sugar, weight, height):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO daily_data (date, time, systolic, diastolic, sugar, weight, height)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (date, time_val, systolic, diastolic, sugar, weight, height))

    conn.commit()
    conn.close()


def query_data(date):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM daily_data WHERE date=?", (date,))
    rows = cursor.fetchall()

    conn.close()
    return rows


def get_trend_data(days=365):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM daily_data")
    rows = cursor.fetchall()

    conn.close()
    return rows


def calculate_bmi(weight, height):
    if not weight or not height:
        return None
    return weight / (height ** 2)


def calculate_mvp(sys, dia):
    if not sys or not dia:
        return None
    return dia + (sys - dia) / 3


def calculate_daily_calorie(weight, height_cm, work_type):
    height = height_cm / 100
    bmi = weight / (height ** 2)

    if bmi < 18.5:
        cal = 35
    elif bmi < 24:
        cal = 30
    else:
        cal = 25

    return cal * weight, bmi, "normal"