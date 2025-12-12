import psycopg2
from psycopg2 import pool
from dotenv import load_dotenv
import os

load_dotenv()

class Database:
    def __init__(self):
        """Initialize database connection pool"""
        try:
            self.connection_pool = psycopg2.pool.SimpleConnectionPool(
                1, 10,
                host="localhost",
                database="habit_tracker",
                user="postgres",
                password=os.getenv("DB_PASSWORD"),
                port="5432"
            )
            if self.connection_pool:
                print("✅ Connection pool created successfully")
        except Exception as e:
            print(f"❌ Error creating connection pool: {e}")
    
    def get_connection(self):
        """Get a connection from the pool"""
        return self.connection_pool.getconn()
    
    def return_connection(self, conn):
        """Return a connection to the pool"""
        self.connection_pool.putconn(conn)
    
    def close_all_connections(self):
        """Close all connections in the pool"""
        if self.connection_pool:
            self.connection_pool.closeall()
            print("✅ All connections closed")

# Test the connection
if __name__ == "__main__":
    db = Database()
    
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"✅ Connected to: {version[0]}")
        cursor.close()
        db.return_connection(conn)
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
    finally:
        db.close_all_connections()