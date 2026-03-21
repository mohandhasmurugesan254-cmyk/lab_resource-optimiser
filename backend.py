import sqlite3

conn = sqlite3.connect("database.db", check_same_thread=False)
c = conn.cursor()

# USERS TABLE
c.execute('''
CREATE TABLE IF NOT EXISTS users (
    username TEXT,
    password TEXT,
    role TEXT
)
''')

# LABS TABLE
c.execute('''
CREATE TABLE IF NOT EXISTS labs (
    lab_name TEXT,
    capacity INTEGER
)
''')

# BOOKINGS TABLE
c.execute('''
CREATE TABLE IF NOT EXISTS bookings (
    lab TEXT,
    date TEXT,
    time TEXT,
    user TEXT
)
''')

conn.commit()

# Add user
def add_user(username, password, role):
    c.execute("INSERT INTO users VALUES (?, ?, ?)", (username, password, role))
    conn.commit()

# Check login
def login(username, password):
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    return c.fetchone()

# Add booking
def add_booking(lab, date, time, user):
    c.execute("INSERT INTO bookings VALUES (?, ?, ?, ?)", (lab, date, time, user))
    conn.commit()

# Check slot
def check_slot(lab, date, time):
    c.execute("SELECT COUNT(*) FROM bookings WHERE lab=? AND date=? AND time=?", (lab, date, time))
    return c.fetchone()[0]