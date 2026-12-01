
import sqlite3

conn = sqlite3.connect("smart_return.db")
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(purchases)")
columns = [row[1] for row in cursor.fetchall()]

if "product_image" not in columns:

    cursor.execute(
        "ALTER TABLE purchases ADD COLUMN product_image VARCHAR(255)"
    )

    print("product_image column added successfully!")

else:

    print("product_image column already exists.")

conn.commit()
conn.close()

print("Migration completed!")
