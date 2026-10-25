CREATE SCHEMA IF NOT EXISTS group_project;

USE group_project;


CREATE TABLE Parent(

	parent_id INT AUTO_INCREMENT PRIMARY KEY,
	parent_name VARCHAR(100) NOT NULL
);


CREATE TABLE Child(

	child_id INT AUTO_INCREMENT PRIMARY KEY,
	child_name VARCHAR(100) NOT NULL,
	parent_id INT NOT NULL,
	location VARCHAR(100) NOT NULL,
	FOREIGN KEY (parent_id) REFERENCES Parent(parent_id)	
);

CREATE TABLE Chore(

	chore_id INT AUTO_INCREMENT PRIMARY KEY,
	chore_name VARCHAR(100) NOT NULL,
	chore_value DECIMAL(10,2) NOT NULL CHECK (chore_value > 0),
	parent_id INT NOT NULL,
	assigned_child_id INT,
	is_active BOOLEAN NOT NULL DEFAULT TRUE,
	FOREIGN KEY (parent_id) REFERENCES Parent(parent_id),
	FOREIGN KEY (assigned_child_id) REFERENCES Child(child_id)
);

CREATE TABLE ChoreCompletion (
    completion_id INT AUTO_INCREMENT PRIMARY KEY,
    chore_id INT NOT NULL,
    child_id INT NOT NULL,
    completed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    status ENUM('pending','approved','rejected') NOT NULL DEFAULT 'pending',

    FOREIGN KEY (chore_id) REFERENCES Chore(chore_id),
    FOREIGN KEY (child_id) REFERENCES Child(child_id)
);


CREATE TABLE Transactions(

	transaction_id INT AUTO_INCREMENT PRIMARY KEY,
    amount DECIMAL(10, 2) NOT NULL CHECK (amount > 0),
    transaction_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    description TEXT,
    child_id INT NOT NULL,
	completion_id INT NOT NULL UNIQUE,

	FOREIGN KEY (completion_id) REFERENCES ChoreCompletion(completion_id),
    FOREIGN KEY (child_id) REFERENCES Child(child_id)

);

CREATE TABLE PetStage (
    stage_id INT AUTO_INCREMENT PRIMARY KEY,
    stage_name VARCHAR(100) NOT NULL,
    theme VARCHAR(50),
    chores_required INT NOT NULL CHECK (chores_required >= 0),
    parent_stage_id INT NULL,
    FOREIGN KEY (parent_stage_id) REFERENCES PetStage(stage_id) 
);



CREATE TABLE Pet (
    pet_id INT AUTO_INCREMENT PRIMARY KEY,
    pet_name VARCHAR(100) NOT NULL,
    child_id INT NOT NULL UNIQUE,
    current_stage_id INT NOT NULL,
    FOREIGN KEY (child_id)  REFERENCES Child(child_id),
    FOREIGN KEY (current_stage_id) REFERENCES PetStage(stage_id)
);
