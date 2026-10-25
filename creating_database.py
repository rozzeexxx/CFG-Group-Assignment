# This file sets up the database for the Flask app. It creates a database called group_project, then creates 
# all seven tables needed for the application.


from db_utils import get_connection


def create_database():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(f"CREATE DATABASE IF NOT EXISTS group_project")
   
    cursor.close()
    connection.close()

def create_tables():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(f"USE group_project")

    tables = {
                "parent" :
                """
                CREATE TABLE IF NOT EXISTS parent(
                parent_id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
                parent_name VARCHAR(100) NOT NULL
                );
                """,

                "child":
                """
                CREATE TABLE IF NOT EXISTS child(
	            child_id INT AUTO_INCREMENT PRIMARY KEY,
	            child_name VARCHAR(100) NOT NULL,
	            parent_id INT NOT NULL,
                location VARCHAR(100) NOT NULL,
	            
                FOREIGN KEY (parent_id) REFERENCES Parent(parent_id)	
                );
                """,

                "chore":
                """
                CREATE TABLE IF NOT EXISTS chore(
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

                "chorecompletion":
                """
                CREATE TABLE IF NOT EXISTS chorecompletion(
                completion_id INT AUTO_INCREMENT PRIMARY KEY,
                chore_id INT NOT NULL,
                child_id INT NOT NULL,
                completed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                status ENUM('pending','approved','rejected') NOT NULL DEFAULT 'pending',
                
                FOREIGN KEY (chore_id) REFERENCES Chore(chore_id),
                FOREIGN KEY (child_id) REFERENCES Child(child_id)
                );
                """,

                "transactions":
                """
                CREATE TABLE IF NOT EXISTS transactions( 
                transaction_id INT AUTO_INCREMENT PRIMARY KEY,
                amount DECIMAL(10, 2) NOT NULL CHECK (amount > 0),
                transaction_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                description text,
                child_id INT NOT NULL,
                completion_id INT NOT NULL UNIQUE,
                FOREIGN KEY (completion_id) REFERENCES chorecompletion(completion_id),
                FOREIGN KEY (child_id) REFERENCES Child(child_id)
                
                );
                """,
            
                "petstage":
                """
                CREATE TABLE IF NOT EXISTS petstage(
                stage_id INT AUTO_INCREMENT PRIMARY KEY,
                stage_name VARCHAR(100) NOT NULL,
                theme VARCHAR(50),
                chores_required INT NOT NULL CHECK (chores_required >= 0),
                parent_stage_id INT NULL,

                FOREIGN KEY (parent_stage_id) REFERENCES PetStage(stage_id) 
                );
                """,

                "pet":
                """
                CREATE TABLE IF NOT EXISTS pet(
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


if __name__ == "__main__":
    create_database()
    create_tables()