import streamlit as st
import sqlite3
import pandas as pd

# SESSION
if "login" not in st.session_state:
    st.session_state.login = False

# DB
conn = sqlite3.connect("final.db", check_same_thread=False)
c = conn.cursor()

# TABLES
c.execute("CREATE TABLE IF NOT EXISTS users (username TEXT, password TEXT, role TEXT)")
c.execute("""CREATE TABLE IF NOT EXISTS bookings 
          (lab TEXT, date TEXT, time TEXT, dept TEXT, section TEXT, students INTEGER, user TEXT)""")
conn.commit()

# DEFAULT ADMIN
c.execute("SELECT * FROM users WHERE username='admin'")
if not c.fetchone():
    c.execute("INSERT INTO users VALUES ('admin','admin123','admin')")
    conn.commit()

st.title("AI Lab Resource Optimizer")

# LOGIN
if not st.session_state.login:
    with st.sidebar.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        login_btn = st.form_submit_button("Login")

    if login_btn:
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()

        if user:
            st.session_state.login = True
            st.session_state.user = username
            st.session_state.role = user[2]
        else:
            st.error("Invalid Login")

# MAIN APP
if st.session_state.login:

    username = st.session_state.user
    role = st.session_state.role

    st.sidebar.success(f"{username} ({role})")

    # LOGOUT
    if st.sidebar.button("Logout"):
        st.session_state.login = False
        st.rerun()

    # MENU
    menu = st.sidebar.selectbox("Menu", ["Dashboard", "Booking", "User Management", "History", "AI Analysis"])

    # DASHBOARD
    if menu == "Dashboard":
        st.header("Dashboard")

        c.execute("SELECT COUNT(*) FROM users")
        users = c.fetchone()[0]

        c.execute("SELECT COUNT(*) FROM bookings")
        bookings = c.fetchone()[0]

        st.metric("Total Users", users)
        st.metric("Total Bookings", bookings)

        df = pd.read_sql_query("SELECT * FROM bookings", conn)

        if not df.empty:
            st.write("Peak Time:", df['time'].value_counts().idxmax())
            st.write("Most Used Lab:", df['lab'].value_counts().idxmax())
        else:
            st.write("No Data Yet")

    # BOOKING
    elif menu == "Booking":

        if role == "admin":
            st.header("Admin Booking Control")

            lab = st.selectbox("Lab", [f"Lab {i}" for i in range(1,9)])
            date = st.date_input("Date")
            time = st.selectbox("Time", ["10-11","11-12","12-1","2-3"])

            dept = st.selectbox("Department", ["M.TECH CSE", "CSE", "ECE", "EEE", "CHEM", "AIDS"])
            section = st.selectbox("Section", ["A", "B"])

            students = st.number_input("Number of Students", min_value=1, max_value=60)

            c.execute("SELECT SUM(students) FROM bookings WHERE lab=? AND date=? AND time=?", 
                      (lab,str(date),time))
            result = c.fetchone()[0]
            count = result if result else 0

            st.write(f"Occupied: {count} / 60")

            if st.button("Allocate Slot"):
                if count + students > 60:
                    st.error("Capacity Exceeded")
                else:
                    c.execute("INSERT INTO bookings VALUES (?,?,?,?,?,?,?)",
                              (lab,str(date),time,dept,section,students,username))
                    conn.commit()
                    st.success("Slot Allocated")

        else:
            st.header("Lab Schedule (View Only)")
            st.info("Only admin can modify bookings")

            c.execute("SELECT lab, date, time, dept, section, students FROM bookings")
            rows = c.fetchall()

            for row in rows:
                st.write(f"Lab: {row[0]} | Date: {row[1]} | Time: {row[2]} | Dept: {row[3]} | Sec: {row[4]} | Students: {row[5]}")

    # USER MANAGEMENT
    elif menu == "User Management":
        if role == "admin":
            st.header("User Management")

            new_user = st.text_input("Username")
            new_pass = st.text_input("Password")
            new_role = st.selectbox("Role", ["student", "staff", "lab technician"])

            if st.button("Add User"):
                c.execute("INSERT INTO users VALUES (?,?,?)",(new_user,new_pass,new_role))
                conn.commit()
                st.success("User Added")

            st.subheader("All Users")

            c.execute("SELECT rowid, * FROM users")
            rows = c.fetchall()

            for u in rows:
                st.write(u)

                if st.button(f"Delete User {u[0]}", key=f"user{u[0]}"):
                    c.execute("DELETE FROM users WHERE rowid=?", (u[0],))
                    conn.commit()
                    st.success("User Deleted")

        else:
            st.error("Access Denied")

    # HISTORY
    elif menu == "History":
        st.header("Booking History")

        c.execute("SELECT rowid, * FROM bookings")
        rows = c.fetchall()

        for row in rows:
            st.write(row)

            if role == "admin":
                if st.button(f"Delete {row[0]}", key=row[0]):
                    c.execute("DELETE FROM bookings WHERE rowid=?", (row[0],))
                    conn.commit()
                    st.success("Deleted")

    # AI ANALYSIS
    elif menu == "AI Analysis":
        st.header("AI Analysis")

        df = pd.read_sql_query("SELECT * FROM bookings", conn)

        if df.empty:
            st.write("No Data")
        else:
            st.write("Peak Time:", df['time'].value_counts().idxmax())
            st.write("Most Used Lab:", df['lab'].value_counts().idxmax())