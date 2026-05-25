import sqlite3

def upgrade_db():
    conn = sqlite3.connect('farmconnect.db')
    cursor = conn.cursor()
    
    # Add columns to Crop table
    try:
        cursor.execute("ALTER TABLE crop ADD COLUMN waste_category VARCHAR(50)")
        print("Added waste_category to crop")
    except sqlite3.OperationalError as e:
        print(f"Skipped waste_category: {e}")
        
    try:
        cursor.execute("ALTER TABLE crop ADD COLUMN emergency_pickup BOOLEAN DEFAULT 0")
        print("Added emergency_pickup to crop")
    except sqlite3.OperationalError as e:
        print(f"Skipped emergency_pickup: {e}")
        
    try:
        cursor.execute("ALTER TABLE crop ADD COLUMN latitude FLOAT")
        print("Added latitude to crop")
    except sqlite3.OperationalError as e:
        print(f"Skipped latitude (crop): {e}")
        
    try:
        cursor.execute("ALTER TABLE crop ADD COLUMN longitude FLOAT")
        print("Added longitude to crop")
    except sqlite3.OperationalError as e:
        print(f"Skipped longitude (crop): {e}")

    # Add columns to User table
    try:
        cursor.execute("ALTER TABLE user ADD COLUMN latitude FLOAT")
        print("Added latitude to user")
    except sqlite3.OperationalError as e:
        print(f"Skipped latitude (user): {e}")
        
    try:
        cursor.execute("ALTER TABLE user ADD COLUMN longitude FLOAT")
        print("Added longitude to user")
    except sqlite3.OperationalError as e:
        print(f"Skipped longitude (user): {e}")
        
    conn.commit()
    conn.close()
    print("Database upgrade complete.")

if __name__ == '__main__':
    upgrade_db()
