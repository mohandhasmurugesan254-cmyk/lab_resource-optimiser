import streamlit as st
from backend import login, add_user, add_booking, check_slot
from ai_model import get_analysis

st.title("AI Lab Resource Optimizer")

# LOGIN
st.sidebar.title("Login")
username = st.sidebar.text_input("Username")
password = st.sidebar.text_input("Password", type="password")

if st.sidebar.button("Login"):
    user = login(username, password)

    if user:
        role = user[2]
        st.success(f"Welcome {username} ({role})")

        # ADMIN PANEL
        if role == "admin":
            st.header("Admin Panel")

            new_user = st.text_input("New Username")
            new_pass = st.text_input("New Password")
            new_role = st.selectbox("Role", ["student", "staff", "lab technician"])

            if st.button("Create User"):
                add_user(new_user, new_pass, new_role)
                st.success("User Created")

        # BOOKING
        st.header("Lab Booking")

        with st.form("booking_form"):
            lab = st.selectbox("Select Lab", [f"Lab {i}" for i in range(1, 9)])
            date = st.date_input("Date")
            time = st.selectbox("Time", ["10-11", "11-12", "12-1", "2-3"])
            book = st.form_submit_button("Book Slot")

        if book:
            c.execute("SELECT COUNT(*) FROM bookings WHERE lab=? AND date=? AND time=?", 
                      (lab, str(date), time))
            count = c.fetchone()[0]

            if count >= 60:
                st.error("Lab Full (Max 60)")
            else:
                c.execute("INSERT INTO bookings VALUES (?,?,?,?)", 
                          (lab, str(date), time, username))
                conn.commit()
                st.success("Booking Confirmed")
        # AI ANALYSIS
        st.header("AI Analysis")
        peak, lab_used = get_analysis()

        st.write("Peak Time:", peak)
        st.write("Most Used Lab:", lab_used)

    else:
        st.error("Invalid Login")