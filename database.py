import mysql.connector
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Create connection
connection = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

# Create cursor
cursor = connection.cursor()

print("✅ Database Connected Successfully!")