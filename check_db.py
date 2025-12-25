import sqlite3

conn = sqlite3.connect('admit_cards.db')
cursor = conn.cursor()

# Check tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
print("Tables:", cursor.fetchall())

# Check attendance
cursor.execute("SELECT * FROM attendance")
rows = cursor.fetchall()
print(f"\nAttendance Records ({len(rows)} total):")
for row in rows:
    print(row)

conn.close()
