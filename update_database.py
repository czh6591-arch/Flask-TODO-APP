import sqlite3
import os

# Connect to the database
db_path = os.path.join(os.path.dirname(__file__), 'instance', 'todo.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Check if priority column exists
cursor.execute("PRAGMA table_info(task)")
columns = [column[1] for column in cursor.fetchall()]

if 'priority' not in columns:
    # Add priority column
    cursor.execute("ALTER TABLE task ADD COLUMN priority VARCHAR(20) DEFAULT 'Medium'")
    conn.commit()
    print("Successfully added priority column to task table")
else:
    print("Priority column already exists")

# Close connection
conn.close()