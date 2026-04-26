import mysql.connector
from db_config import DB_CONFIG


def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as e:
        print(f"  Database connection failed: {e}")
        return None


def test_connection():
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"  Connected to MySQL {version[0]}")
        cursor.close()
        conn.close()
        return True
    return False
