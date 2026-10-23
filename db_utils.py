# This file handles the connection between my Python code and my database.

import mysql.connector
from config import db_config

# Get connection to be able to connect my flask to the database.
# I added connection error handling here so it's caught when used by the helper queries which handle errors after DB is connected
def get_connection():
    try:
        return mysql.connector.connect(**db_config)
    except mysql.connector.Error as error:
        print(f"Connection failed {error}")
        raise

# Testing the connection when running this file directly.
if __name__ == "__main__":
    try:
        connection = get_connection()
        print("Successfully connected to MySQL!")
        connection.close()
    except mysql.connector.Error as error:
        print(f"Connection failed: {error}")
        



# """Database queries
# These functions will be called by their respective classes in the classes.py"""

# # connection is imported from config

# Helper functions that executes the queries, handling the db connection & cursor, try/except
def fetch(query, parameter, fetch_one):
    """This is used in the fetch all or fetch one queries"""
    with get_connection() as db:
        with db.cursor(dictionary=True) as cursor:
            try:
                cursor.execute(query, parameter)
                return cursor.fetchone() if fetch_one else cursor.fetchall()
            except mysql.connector.Error as error:
                print(f"Query failed {error}")
                raise


def fetch_all_query(query, parameter=None):
    """Use this to return every matching row as a list of dictionaries (empty list if none)."""
    return fetch(query, parameter, fetch_one=False)


def fetch_one_query(query, parameter=None):
    """Use this to return the first matching row as a dictionary, or None if nothing matches."""
    return fetch(query, parameter, fetch_one=True)

def modify_query(query, parameter = None):
    """Use this for modification queries to the DB, it returns the ID of the row you inserted too"""
    with get_connection() as db:
        with db.cursor() as cursor:
            try:
                cursor.execute(query, parameter)
                db.commit()
                return cursor.lastrowid
            except mysql.connector.Error as error:
                db.rollback()
                print(f"Query failed {error}")
                raise

# """ These are for adding new parents and children into the DB, and selecting them for queries"""
# # insert_parent()

# # insert_child()

# # select_parent() - selects the parent row

# # select_child() -> selects the child row belonging to the parent

# """ Chore related db queries """
# # insert_chore() -> new chore created

# # select_chore() -> selects one chore using it's ID

# # select_all_chores() -> selects all active chores for this child

# # update_inactive_chore() -> updates the chore to inactive

# """ Chore completion related db queries """
# # insert_completion() -> used when the child is marking a chore as complete (INSERT NOT UPDATE - pending approval by parent)

# # select_completion() -> select one completed chore

# # select_pending_completions() -> selects all pending completed chores for the parent

# # approve_pay() -> marks completed chore as approved and inserts the payment -- make sure this is done in one db connection since it's two parts

# # reject_completion() -> parent rejects chore completion, completion updated to rejected

# # count_approved_chores() -> gives the count of all the child's approved chores

# # sum_transactions() -> sum child's transactions to give balance

# """ Pet db queries """
# # insert_pet() -> creates the child's pet stored into the db

# # select_pet() -> selects the pet, also should return location

# # update_stage() -> updates the pet's stage to next evolution

# # select_all_evolutions() -> selects all stages creating the evolution tree



