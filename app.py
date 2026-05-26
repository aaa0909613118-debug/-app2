import sqlite3
import datetime
import pandas as pd
import streamlit as st
DB_NAME = "health.db"
# ==========================================
# 原始資料庫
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
def get_trend_data():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM daily_data ORDER BY date ASC, time ASC", conn)
    conn.close()
    return df
def calculate_bmi(weight, height_cm):
    if not weight or not height_cm:
        return None
    height_m = height_cm / 100
    return weight / (height_m ** 2)


def calculate_mvp(sys, dia):
    if not sys or not dia:
        return None
    return dia + (sys - dia) / 3


def calculate_daily_calorie(weight, height_cm, work_type="一般"):
    if not weight or not height_cm:
        return 0, 0
    height_m = height_cm / 100
    bmi = weight / (height_m ** 2)

    if bmi < 18.5:
        cal = 35
    elif bmi < 24:
        cal = 30
    else:
        cal = 25

    return cal * weight, bmi

init_db()

# ==========================================
#Streamlit
st.set_page_config(page_title="個人健康管理系統", page_icon="", layout="wide")

st.title("個人健康動態管理系統")
st.write("輕鬆記錄每天的血壓、血糖與身體組成，掌握健康趨勢！")


tab1, tab2, tab3 = st.tabs(["新增健康紀錄", "歷史紀錄查詢", "健康趨勢圖表"])

# ------------------------------------------
#新增健康紀錄
with tab1:
    st.header("新增今日數值")

    with st.form("health_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            date_input = st.date_input("日期", datetime.date.today())
            time_input = st.time_input("時間", datetime.datetime.now().time())
            date_str = date_input.strftime("%Y-%m-%d")
            time_str = time_input.strftime("%H:%M")

            st.markdown("---")
            weight = st.number_input("體重 (kg)", min_value=10.0, max_value=200.0, value=60.0, step=0.1)
            height = st.number_input("身高 (cm)", min_value=50.0, max_value=250.0, value=165.0, step=0.1)

        with col2:
            systolic = st.number_input("收縮壓 (mmHg)", min_value=50, max_value=250, value=120)
            diastolic = st.number_input("舒張壓 (mmHg)", min_value=30, max_value=150, value=80)
            sugar = st.number_input("血糖 (mg/dL)", min_value=30, max_value=500, value=95)
            work_type = st.selectbox("每日工作強度", ["輕度工作", "中度工作", "重度工作"])
        submit_btn = st.form_submit_button("儲存紀錄")

    if submit_btn:
        add_data(date_str, time_str, systolic, diastolic, sugar, weight, height)
        st.success(f" 成功儲存 {date_str} {time_str} 的紀錄！")

        # 即時計算顯示
        bmi = calculate_bmi(weight, height)
        mvp = calculate_mvp(systolic, diastolic)
        cal, _ = calculate_daily_calorie(weight, height, work_type)

        st.markdown("###本次量測健康指標分析")
        res_col1, res_col2, res_col3 = st.columns(3)
        res_col1.metric(label="BMI 指數", value=f"{bmi:.2f}")
        res_col2.metric(label="平均動脈壓 (MVP)", value=f"{mvp:.1f} mmHg")
        res_col3.metric(label="建議每日熱量攝取", value=f"{cal:.0f} kcal")
# ------------------------------------------
#歷史紀錄查詢
with tab2:
    st.header("歷史紀錄查詢")
    search_date = st.date_input("選擇查詢日期", datetime.date.today())
    search_date_str = search_date.strftime("%Y-%m-%d")

    if st.button("開始查詢"):
        rows = query_data(search_date_str)
        if rows:
            df_query = pd.DataFrame(rows, columns=["ID", "日期", "時間", "收縮壓", "舒張壓", "血糖", "體重", "身高"])
            st.dataframe(df_query.drop(columns=["ID"]), use_container_width=True)
        else:
            st.info(f" {search_date_str} 查無任何健康紀錄。")

# ------------------------------------------
#圖表
with tab3:
    st.header("健康趨勢視覺化")
    df_trend = get_trend_data()
    if not df_trend.empty:
        df_trend["時間點"] = df_trend["date"] + " " + df_trend["time"]
        st.subheader("血壓變動趨勢 (收縮壓 / 舒張壓)")
        st.line_chart(df_trend, x="時間點", y=["systolic", "diastolic"])
        st.subheader("血糖變動趨勢")
        st.line_chart(df_trend, x="時間點", y="sugar", color="#FF4B4B")
        st.subheader("所有歷史數據總覽")
        st.dataframe(df_trend.drop(columns=["id", "時間點"]), use_container_width=True)
    else:
        st.info("目前資料庫中尚無數據，請先至第一頁新增紀錄。")