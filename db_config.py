import streamlit as st

DB_CONFIG = {
    "host": st.secrets["database"]["host"],
    "dbname": st.secrets["database"]["dbname"],
    "user": st.secrets["database"]["user"],
    "password": st.secrets["database"]["password"],
    "port": int(st.secrets["database"]["port"]),
    "sslmode": "require",
}