import sqlite3
import pandas as pd
import os

DB_NAME = "aadhaar_engine.db"

def get_connection():
    """Returns a connection to the SQLite database."""
    return sqlite3.connect(DB_NAME)

def init_db():
    """Initializes the database schema."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS aadhaar_records (
            RecordID TEXT PRIMARY KEY,
            Timestamp DATETIME,
            State TEXT,
            District TEXT,
            Age INTEGER,
            Gender TEXT,
            RequestType TEXT,
            Status TEXT,
            RejectionReason TEXT,
            ProcessingTimeDays INTEGER
        )
    """)
    
    conn.commit()
    conn.close()
    print(f"Database {DB_NAME} initialized.")

def save_to_db(df):
    """Saves a DataFrame to the SQLite database."""
    conn = get_connection()
    df.to_sql("aadhaar_records", conn, if_exists="replace", index=False)
    conn.commit()
    conn.close()
    print(f"Saved {len(df)} records to database.")

def load_from_db():
    """Loads all records from the database into a DataFrame."""
    if not os.path.exists(DB_NAME):
        return None
        
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM aadhaar_records", conn)
    conn.close()
    
    # Convert Timestamp back to datetime objects
    df['Timestamp'] = pd.to_datetime(df['Timestamp'])
    return df

if __name__ == "__main__":
    init_db()
