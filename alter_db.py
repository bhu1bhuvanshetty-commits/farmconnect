import sqlite3

def alter_db():
    conn = sqlite3.connect('farmconnect.db')
    cursor = conn.cursor()
    
    queries = [
        "ALTER TABLE user ADD COLUMN trust_score FLOAT DEFAULT 85.0",
        "ALTER TABLE user ADD COLUMN total_sales INTEGER DEFAULT 0",
        "ALTER TABLE crop ADD COLUMN predicted_price FLOAT",
        "ALTER TABLE crop ADD COLUMN quality_grade VARCHAR(10)",
        "ALTER TABLE crop ADD COLUMN demand_level VARCHAR(20)"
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
