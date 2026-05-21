import sqlite3

def alter_db():
    conn = sqlite3.connect('farmconnect.db')
    cursor = conn.cursor()
    
    queries = [
        "ALTER TABLE crop ADD COLUMN valid_until DATETIME",
        "ALTER TABLE crop ADD COLUMN is_waste BOOLEAN DEFAULT 0"
    ]
    
    for query in queries:
        try:
            cursor.execute(query)
            print(f"Success: {query}")
        except sqlite3.OperationalError as e:
            print(f"Error executing '{query}': {e}")
            
    conn.commit()
    conn.close()
    print("Done altering database.")

if __name__ == '__main__':
    alter_db()
