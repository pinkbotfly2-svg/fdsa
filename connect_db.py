import os
import psycopg2

# Fetch the database URL from the environment variables
database_url = os.getenv('DATABASE_URL')

# Connect to your Neon database
try:
    connection = psycopg2.connect(database_url)
    print("Successfully connected to the database")
except Exception as e:
    print(f"An error occurred: {e}")