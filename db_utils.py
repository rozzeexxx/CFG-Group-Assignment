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
def insert_chore(chore_name, chore_value, parent_id, assigned_child_id):
    """creates a new chore and returns the chore_id"""
    query = """
            INSERT INTO Chore
            (chore_name, chore_value, parent_id, assigned_child_id)
            VALUES (%s, %s, %s, %s)"""
    parameters = [chore_name, chore_value, parent_id, assigned_child_id]
    return modify_query(query, parameters)


def select_chore(chore_id):
    """selects one chore using it's ID"""
    query = """
            SELECT * FROM Chore
            WHERE chore_id = %s"""
    parameters = [chore_id]
    return fetch_one_query(query, parameters)


# # select_all_chores() -> selects all active chores for this child

# # update_inactive_chore() -> updates the chore to inactive

# """ Chore completion related db queries """
def insert_completion(chore_id, child_id, status=None):
    """used when the child is marking a chore as complete (INSERT NOT UPDATE - pending approval by parent)"""
    if status is None:
        status = "pending"
    query = """
            INSERT INTO ChoreCompletion
            (chore_id, child_id, status)
            VALUES (%s, %s, %s)"""
    parameters = [chore_id, child_id, status]
    return modify_query(query, parameters)


# # select_completion() -> select one completed chore

# # select_pending_completions() -> selects all pending completed chores for the parent

# # approve_pay() -> marks completed chore as approved and inserts the payment -- make sure this is done in one db connection since it's two parts

# # reject_completion() -> parent rejects chore completion, completion updated to rejected

# # count_approved_chores() -> gives the count of all the child's approved chores

# # sum_transactions() -> sum child's transactions to give balance

# """ Pet db queries """
def insert_pet(pet_name, child_id, current_stage_id):
    """ creates pet for child and returns the pet_id"""
    query = """
            INSERT INTO Pet
            (pet_name, child_id, current_stage_id)
            VALUES (%s, %s, %s)"""
    parameters = [pet_name, child_id, current_stage_id]
    return modify_query(query, parameters)
    

def select_pet(child_id):
    """ returns the child's pet details and location"""
    query = """
            SELECT
            Pet.pet_id, Pet.pet_name, Pet.child_id, Pet.current_stage_id, Child.location
            FROM Pet JOIN Child USING (child_id)
            WHERE child_id = %s"""
    parameters = [child_id]
    return fetch_one_query(query, parameters)

def update_stage(pet_id, next_stage_id):
    """ updates the pet's current stage to the next one """
    query = """
            UPDATE Pet
            SET current_stage_id = %s
            WHERE pet_id = %s"""
    parameters = [next_stage_id, pet_id]
    modify_query(query, parameters)

def select_all_evolutions():
    """ selects all stages to build the evolution tree returned as a list of dictionaries """
    query = """
            SELECT * FROM PetStage
            """
    return fetch_all_query(query)

# -----------------------------------------------------------------------------------------------------------------------------------

# Database queries for child table and location of the pet.

# Checking if we have the required child.
def fetch_child_by_id(child_id):

    query = """
            SELECT * 
            FROM Child 
            WHERE child_id = %s
    """

    result = fetch(query, (child_id,), True)
    return result


# Listing a child's chores.
def fetch_chores_for_child(child_id):

    query = """
        SELECT chore_name , chore_id, chore_value
        FROM Chore 
        WHERE assigned_child_id = %s
        and is_active = TRUE
    """
 
    result = fetch_all_query(query, (child_id,))
    return result


# Get the specified child's balance.
def get_child_balance(child_id):

    # Usage of COALESCE(SUM(amount), 0) : means that if the child has no transactions, the result will be 0 instead of NULL.
   
    query = """
        SELECT COALESCE(SUM(amount), 0) AS balance
        FROM Transactions
        WHERE child_id = %s
    """
    
    result = fetch(query, (child_id,), True)
    return result["balance"]

# Get the completed chores for the specified child.

def get_chore_count(child_id):

    query = """
        SELECT COUNT(*) AS chore_count
        FROM ChoreCompletion
        WHERE child_id = %s
            AND status = 'approved'
    """

    result = fetch(query, (child_id,), True)
    return result["chore_count"]


# Get the location of the pet. I have to join the tables to be able to do that.
def get_pet_with_child_city(pet_id):

    query = """
        SELECT Pet.pet_id, Pet.child_id, Child.location 
        FROM Pet 
        JOIN Child ON Pet.child_id = Child.child_id
        WHERE Pet.pet_id = %s

    """
    result = fetch(query, (pet_id,), True)
    return result

# --------------------------------------------------------------------------------------------------------------
# - - -  Chore Completion - - - # 

def select_completion(completion_id):
   """Selects one completed chore by its ID"""
   query = """
        SELECT cc.completion_id, cc.chore_id, cc.child_id, cc.status, c.chore_name, c.chore_value, c.parent_id
        FROM ChoreCompletion cc
        JOIN Chore c ON cc.chore_id = c.chore_id
        WHERE cc.completion_id = %s
    """
   return fetch_one_query(query, [completion_id])

def select_pending_completions(parent_id):
    """Selects all pending completed chores for a specific parent"""
    query = """
        SELECT cc.completion_id, cc.chore_id, cc.child_id, cc.status, c.chore_name, c.chore_value, c.parent_id
        FROM ChoreCompletion cc
        JOIN Chore c ON cc.chore_id = c.chore_id
        WHERE c.parent_id = %s AND cc.status = 'pending'
    """
    return fetch_all_query(query, [parent_id])

def approve_completion_and_pay(completion_id):
    """Marks a completed chore as approved and inserts the payment into the transactions section within one single database connection"""
    with get_connection() as db:
        with db.cursor(dictionary=True) as cursor:
            try:
                # Getting completion details alongside the chore value and child_id
                cursor.execute("""
                SELECT cc.completion_id, cc.chore_id, cc.child_id, cc.status, c.chore_value
                FROM ChoreCompletion cc
                JOIN Chore c ON cc.chore_id = c.chore_id
                WHERE cc.completion_id = %s
                """, (completion_id,))
                completion = cursor.fetchone()

                if not completion:
                    raise ValueError("Chore completion not found")

                if completion['status'] != 'pending':
                    raise ValueError("Chore completion is being reviewed")

                # Updating the ChoreCompletion status to 'approved'
                cursor.execute("""
                    UPDATE ChoreCompletion
                    SET status = 'approved'
                    WHERE completion_id = %s
                """, (completion_id,))

                # Inserting the payment into the Transactions table so the child's balance can update
                cursor.execute("""
                    INSERT INTO Transactions (child_id, amount)
                    VALUES (%s, %s)
                """, (completion['child_id'], completion['chore_value']))

                db.commit()
                return {"message": "This chore has been approved and your payment has been recorded successfully"}
            except Exception as error:
                db.rollback()
                print(f"Approve and pay has failed: {error}")
                raise 


def reject_completion(completion_id):
    """Parent rejects completion of chore, completion updated to rejected"""
    query = """
        UPDATE ChoreCompletion
        SET status = 'rejected'
        WHERE completion_id = %s
    """
    return modify_query(query, [completion_id])