import sqlite3

connection = sqlite3.connect("bike_agent.db")
cursor = connection.cursor()
cursor.execute("""
    SELECT * FROM agent_records
    ORDER BY id DESC
    LIMIT 5
""")
records = cursor.fetchall()
for record in records:
    print(record)
connection.close()
