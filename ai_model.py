import sqlite3
import pandas as pd

def get_analysis():
    conn = sqlite3.connect("database.db")
    df = pd.read_sql_query("SELECT * FROM bookings", conn)

    if df.empty:
        return "No Data", "No Data"

    peak_time = df['time'].value_counts().idxmax()
    most_used_lab = df['lab'].value_counts().idxmax()

    return peak_time, most_used_lab