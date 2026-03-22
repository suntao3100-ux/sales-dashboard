import streamlit as st


def check_login():
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False

    if st.session_state.logged_in:
        return True

    st.title("Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        admin_user = st.secrets["auth"]["username"]
        admin_pass = st.secrets["auth"]["password"]

        if username == admin_user and password == admin_pass:
            st.session_state.logged_in = True
            st.success("Login สำเร็จ")
            st.rerun()
        else:
            st.error("Username หรือ Password ไม่ถูกต้อง")

    return False


def logout_button():
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()