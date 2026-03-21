from backend import add_user
import sqlite3

conn = sqlite3.connect("database.db")
c = conn.cursor()

# Add labs
labs = [f"Lab {i}" for i in range(1, 9)]
for lab in labs:
    c.execute("INSERT INTO labs VALUES (?, ?)", (lab, 60))

conn.commit()

# Admin
add_user("admin", "admin123", "admin")

# Users
add_user("student1", "123", "student")
add_user("staff1", "123", "staff")
add_user("tech1", "123", "lab technician")

print("Setup Done")