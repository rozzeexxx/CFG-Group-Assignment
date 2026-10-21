import mysql.connector

# This file reads the credentials from the .env file and puts them into
# the db_config dictionary.

import os
from dotenv import load_dotenv

# returns a connection
load_dotenv()

db_config = {

    "host": os.getenv("DB_HOST"),
    "port" : 3306,
    "user" : os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    #"database": os.getenv("DB_NAME")


}

# I don't think we need this.
# def db_connection():
#     return mysql.connector.connect(
#         host= os.getenv("DB_HOST"),
#         port= 3306,
#         user= os.getenv("DB_USER"),
#         password= os.getenv("DB_PASS"),
#         database = ""
#         )