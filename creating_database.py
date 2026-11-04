# This file sets up the database for the Flask app. It creates a database called group_project, then creates 
# all seven tables needed for the application. Seed data is added to PetStage.


from db_utils import get_connection
import mysql.connector


def create_database():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("CREATE DATABASE IF NOT EXISTS group_project")
   
    cursor.close()
    connection.close()

def create_tables():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("USE group_project")

    tables = {
                "Parent" :
                """
                CREATE TABLE IF NOT EXISTS Parent(
                parent_id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
                parent_name VARCHAR(100) NOT NULL
                );
                """,

                "Child":
                """
                CREATE TABLE IF NOT EXISTS Child(
	            child_id INT AUTO_INCREMENT PRIMARY KEY,
	            child_name VARCHAR(100) NOT NULL,
	            parent_id INT NOT NULL,
                location VARCHAR(100) NOT NULL,
	            
                FOREIGN KEY (parent_id) REFERENCES Parent(parent_id)	
                );
                """,

                "Chore":
                """
                CREATE TABLE IF NOT EXISTS Chore(
	           	chore_id INT AUTO_INCREMENT PRIMARY KEY,
	            chore_name VARCHAR(100) NOT NULL,
	            chore_value DECIMAL(10,2) NOT NULL CHECK (chore_value > 0),
                parent_id INT NOT NULL,
                assigned_child_id INT,
                is_active BOOLEAN NOT NULL DEFAULT TRUE,
	            
                FOREIGN KEY (parent_id) REFERENCES Parent(parent_id),
	            FOREIGN KEY (assigned_child_id) REFERENCES Child(child_id)
		
                );
                """,

                "ChoreCompletion":
                """
                CREATE TABLE IF NOT EXISTS ChoreCompletion(
                completion_id INT AUTO_INCREMENT PRIMARY KEY,
                chore_id INT NOT NULL,
                child_id INT NOT NULL,
                completed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                status ENUM('pending','approved','rejected') NOT NULL DEFAULT 'pending',
                
                FOREIGN KEY (chore_id) REFERENCES Chore(chore_id),
                FOREIGN KEY (child_id) REFERENCES Child(child_id)
                );
                """,

                "Transactions":
                """
                CREATE TABLE IF NOT EXISTS Transactions( 
                transaction_id INT AUTO_INCREMENT PRIMARY KEY,
                amount DECIMAL(10, 2) NOT NULL CHECK (amount > 0),
                transaction_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                description text,
                child_id INT NOT NULL,
                completion_id INT NOT NULL UNIQUE,
                FOREIGN KEY (completion_id) REFERENCES ChoreCompletion(completion_id),
                FOREIGN KEY (child_id) REFERENCES Child(child_id)
                
                );
                """,
            
                "PetStage":
                """
                CREATE TABLE IF NOT EXISTS PetStage(
                stage_id INT AUTO_INCREMENT PRIMARY KEY,
                stage_name VARCHAR(100) NOT NULL,
                theme VARCHAR(50),
                chores_required INT NOT NULL CHECK (chores_required >= 0),
                parent_stage_id INT NULL,

                FOREIGN KEY (parent_stage_id) REFERENCES PetStage(stage_id) 
                );
                """,

                "Pet":
                """
                CREATE TABLE IF NOT EXISTS Pet(
                pet_id INT AUTO_INCREMENT PRIMARY KEY,
                pet_name VARCHAR(100) NOT NULL,
                child_id INT NOT NULL UNIQUE,
                current_stage_id INT NOT NULL,
                FOREIGN KEY (child_id)  REFERENCES Child(child_id),
                FOREIGN KEY (current_stage_id) REFERENCES PetStage(stage_id)
                );
                
                """
            }


    for table_name, query in tables.items():
        cursor.execute(query)
        print(f"Table {table_name} is created.")

    connection.commit()

    cursor.close()
    connection.close()

def add_data_pet_stages():
    """ adding seed data into PetStage, ignoring if rows already exist """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("USE group_project")

    pet_stage_insert = [
        (1, "Kitten", None, 0, None), # Starter stage
        (2, "Astronaut Kitten", "Space Explorers", 10, 1),
        (3, "Princess Kitten", "Princesses", 10, 1),
        (4, "Brave Kitten", "Superheroes", 10, 1),
        (5, "Galaxy Cat", "Space Explorers", 25, 2),
        (6, "Queen Cat", "Princesses", 25, 3),
        (7, "Superhero Cat", "Superheroes", 25, 4)
    ]
    query = """
            INSERT IGNORE INTO PetStage
            (stage_id, stage_name, theme, chores_required, parent_stage_id)
            VALUES (%s, %s, %s, %s, %s)"""
    
    try:
        for row in pet_stage_insert:
            cursor.execute(query, row)
        connection.commit()
    except mysql.connector.Error as error:
        print(f"PetStage data insert failed: {error}")
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()

def add_dummy_data():
    """ adding dummy account data, with child ID 1 Ralph having completed enough chores to evolve """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("USE group_project")

    parent_insert = [
        (1, "Amanda")
    ]
    parent_query = """
            INSERT IGNORE INTO Parent
            (parent_id, parent_name)
            VALUES (%s, %s)"""

    child_insert = [
        (1, "Ralph", 1, "Cornwall"),
        (2, "Winston", 1, "Cornwall")
    ]
    child_query = """
            INSERT IGNORE INTO Child
            (child_id, child_name, parent_id, location)
            VALUES (%s, %s, %s, %s)"""
    
    chore_insert = [
        (1, "Tidy your bedroom", 2.50, 1, 1),
        (2, "Wash the dishes", 5.00, 1, 1),
        (3, "Feed the cat", 0.50, 1, 1),
        (4, "Hoover the house", 5.00, 1, 1),
    ]

    chore_query = """
        INSERT IGNORE INTO Chore
        (chore_id, chore_name, chore_value, parent_id, assigned_child_id)
        VALUES (%s, %s, %s, %s, %s)"""
    
    completion_insert = [
        (1, 1, 1, "approved"),
        (2, 1, 1, "approved"),
        (3, 1, 1, "approved"),
        (4, 1, 1, "approved"),
        (5, 2, 1, "approved"),
        (6, 2, 1, "approved"),
        (7, 2, 1, "approved"),
        (8, 3, 1, "approved"),
        (9, 3, 1, "approved"),
        (10, 3, 1, "approved"),
        (11, 1, 1, "pending"),
        (12, 2, 1, "pending"),
        (13, 3, 1, "rejected"),
    ]
    completion_query = """
        INSERT IGNORE INTO ChoreCompletion
        (completion_id, chore_id, child_id, status)
        VALUES (%s, %s, %s, %s)"""

    transaction_insert = [
    (1, 1.00, "Tidy bedroom", 1, 1),
    (2, 1.00, "Tidy bedroom", 1, 2),
    (3, 1.00, "Tidy bedroom", 1, 3),
    (4, 1.00, "Tidy bedroom", 1, 4),
    (5, 0.50, "Wash dishes", 1, 5),
    (6, 0.50, "Wash dishes", 1, 6),
    (7, 0.50, "Wash dishes", 1, 7),
    (8, 0.50, "Feed the cat", 1, 8),
    (9, 0.50, "Feed the cat", 1, 9),
    (10, 0.50, "Feed the cat", 1, 10),
    ]

    transaction_query = """
        INSERT IGNORE INTO Transactions
        (transaction_id, amount, description, child_id, completion_id)
        VALUES (%s, %s, %s, %s, %s)"""

    pet_insert = [
    (1, "Fluffy", 1, 1),
    ]

    pet_query = """
        INSERT IGNORE INTO Pet
        (pet_id, pet_name, child_id, current_stage_id)
        VALUES (%s, %s, %s, %s)"""

    try:
        for row in parent_insert:
            cursor.execute(parent_query, row)
        for row in child_insert:
            cursor.execute(child_query, row)
        for row in chore_insert:
            cursor.execute(chore_query, row)
        for row in completion_insert:
            cursor.execute(completion_query, row)
        for row in transaction_insert:
            cursor.execute(transaction_query, row)
        for row in pet_insert:
            cursor.execute(pet_query, row)
        connection.commit()
    except mysql.connector.Error as error:
        print(f"Parent data insert failed: {error}")
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    create_database()
    create_tables()
    add_data_pet_stages()
    add_dummy_data()