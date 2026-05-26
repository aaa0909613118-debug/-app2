import os
import sys
import datetime
import pyttsx3
import pandas as pd
import streamlit as st
import healthy_system as hs
hs.init_db()
tts = pyttsx3.init()
# ================= 語言 =================
LANG = {
    "zh": {"tab1": "輸入", "tab2": "查詢", "tab5": "AI", "btn": "切換語言"},
    "en": {"tab1": "Input", "tab2": "Query", "tab5": "AI", "btn": "Switch"},
    "id": {"tab1": "Input", "tab2": "Cari", "tab5": "AI", "Bahasa": "Bahasa"}
}
LANG["id"]["btn"] = LANG["id"].get("btn", LANG["id"].get("Bahasa"))

# ================= 語言選擇=================
if "lang" not in st.session_state:
    st.session_state["lang"] = None

if st.session_state["lang"] is None:
    st.title("Language / 語言選擇")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("中文"):
            st.session_state["lang"] = "zh"
            st.rerun()
    with col2:
        if st.button("English"):
            st.session_state["lang"] = "en"
            st.rerun()
    with col3:
        if st.button("Indonesia"):
            st.session_state["lang"] = "id"
            st.rerun()
    st.stop()

lang = st.session_state["lang"]
l = LANG[lang]

# ================= 主視窗切換語言按鈕 =================
st.set_page_config(page_title="Healthy System", layout="wide")

col_title, col_lang = st.columns([0.85, 0.15])
with col_title:
    st.title(" Healthy System")
with col_lang:
    if st.button(l["btn"]):
        st.session_state["lang"] = None
        st.rerun()

# ================= 筆記本分頁 =================
tab1, tab2, tab5 = st.tabs([l["tab1"], l["tab2"], l["tab5"]])

# ================= 輸入 =================
with tab1:

    user_input = st.text_input("Input Field", key="entry_field")



    def save():

        hs.add_data("2025-01-01", "08:00", 120, 80, 100, 60, 1.7)
        st.success("Saved")


    if st.button("save"):
        save()

# =================查詢 =================
with tab2:

    def query():
        data = hs.query_data("2025-01-01")
        if data:

            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No data found.")


    if st.button("query"):
        query()

# ================= AI=================
with tab5:

    text_to_speak = st.text_area("Text Box", height=150, key="tts_text")
    def speak():
        if text_to_speak.strip():
            tts.say(text_to_speak)
            tts.runAndWait()
        else:
            st.warning("Please enter some text.")
    if st.button("read"):
        speak()