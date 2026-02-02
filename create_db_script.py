import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import os
from app.core.config import settings

def create_database():
    try:
        # Extract connection details from settings or .env
        # Assuming localhost/postgres/postgres for initial connection to create DB
        # Ideally, getting this from env vars
        user = settings.POSTGRES_USER
        password = settings.POSTGRES_PASSWORD
        host = settings.POSTGRES_SERVER
        port = settings.POSTGRES_PORT
        dbname = settings.POSTGRES_DB
        
        print(f"Connecting to PostgreSQL at {host}:{port} as {user}...")
        
        # Connect to 'postgres' system database to create new DB
        conn = psycopg2.connect(
            user=user, 
            password=password, 
            host=host, 
            port=port,
            dbname="postgres"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = conn.cursor()
        
        # Check if DB exists
        cur.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{dbname}'")
        exists = cur.fetchone()
        if not exists:
            print(f"Database '{dbname}' does not exist. Creating...")
            cur.execute(f"CREATE DATABASE {dbname}")
            print(f"Database '{dbname}' created successfully.")
            
            # Add PostGIS extension
            conn.close()
            
            # Reconnect to the new DB to add extension
            conn = psycopg2.connect(
                user=user, 
                password=password, 
                host=host, 
                port=port,
                dbname=dbname
            )
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cur = conn.cursor()
            print("Enabling PostGIS extension...")
            cur.execute("CREATE EXTENSION IF NOT EXISTS postgis;")
            print("PostGIS extension enabled.")
            
        else:
            print(f"Database '{dbname}' already exists.")
            
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error creating database: {e}")

if __name__ == "__main__":
    create_database()
