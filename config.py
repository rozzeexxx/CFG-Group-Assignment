import mysql.connector
import os
from dotenv import load_dotenv

# returns a connection
load_dotenv()

def db_connection():
    return mysql.connector.connect(
        host= os.getenv("DB_HOST"),
        port= 3306,
        user= os.getenv("DB_USER"),
        password= os.getenv("DB_PASS"),
        database = ""
        )