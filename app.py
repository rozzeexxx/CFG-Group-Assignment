""" this is where our endpoints live """

from flask import Flask, jsonify
import db_utils
import mysql.connector


app = Flask(__name__)

@app.route('/')
def home():
    return jsonify("Welcome to Chore Buddy!")

""" Parent routes - Lina """
# /parents create a parent - Lina

# /parents/<id>/pending list completed chores awaiting review - Lina


""" Children routes - Mikayla & Orsi """
# /children create a child - Mikayla


# /children/<id>/chores list child's chores - Orsi

# /children/<id>/balance balance and chores completed - Orsi

""" Chores routes - Samira & Medha """

# /chores parent adds chore - Medha

# /chores/<id> parent deletes a chore that hasn't been completed - Samira

# /chores/<id>/complete child marks chore as complete - Medha

""" Pet routes - Roselle & Orsi """

# /pets create child's pet - Roselle

# /pets/<id>/future what the child's pet can become - Roselle

# /pets/<id>/evolve evolve the pet - Roselle

# /pets<id>/status what the pet is doing right now using weather API and time - Orsi