CREATE SCHEMA IF NOT EXISTS group_project;

USE group_project;

CREATE TABLE Parent(

	parent_id INT AUTO_INCREMENT PRIMARY KEY,
	parent_name VARCHAR(100) NOT NULL
	
	-- I wouldn't put anything else in this table. The role doesn't matter as the id identifies the parent.
);

CREATE TABLE Child(

	child_id INT AUTO_INCREMENT PRIMARY KEY,
	child_name VARCHAR(100) NOT NULL,
	parent_id INT NOT NULL,
	FOREIGN KEY (parent_id) REFERENCES Parent(parent_id)	
);

CREATE TABLE Chore(

	chore_id INT AUTO_INCREMENT PRIMARY KEY,
	chore_name VARCHAR(100) NOT NULL,
	chore_value DECIMAL(10,2) NOT NULL
		
);

CREATE TABLE ChoreCompletion (
    completion_id INT AUTO_INCREMENT PRIMARY KEY,
    chore_id INT NOT NULL,
    child_id INT NOT NULL,
    completed_at DATETIME,
    is_approved BOOLEAN DEFAULT FALSE,

    FOREIGN KEY (chore_id) REFERENCES Chore(chore_id),
    FOREIGN KEY (child_id) REFERENCES Child(child_id)
);


-- Do we want to track which parent approved the transaction? If so, we need anextra foreign key, like:
-- parent_id INT NOT NULL,
-- FOREIGN KEY (parent_id) REFERENCES Parent(parent_id)
-- Me personally wouldn't.

CREATE TABLE Transactions(

	transaction_id INT AUTO_INCREMENT PRIMARY KEY,
    amount DECIMAL(10, 2) NOT NULL,
    transaction_date DATETIME,
    description VARCHAR(255),
    child_id INT NOT NULL,
    FOREIGN KEY (child_id) REFERENCES Child(child_id)

);

-- To increase the pet level I wouldn't use the external API. Flask can do that.
-- The pet's mood can be varied depending on the weather.

CREATE TABLE Pet(

	pet_id INT AUTO_INCREMENT PRIMARY KEY,
    pet_name VARCHAR(100) NOT NULL,
    pet_type VARCHAR(50) NOT NULL,
    pet_level INT DEFAULT 1,
    child_id INT NOT NULL UNIQUE, -- each child can only have one pet
    FOREIGN KEY (child_id) REFERENCES Child(child_id)
);