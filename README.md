![ Banner ](image/chorebuddy.png)
# :memo: [Group Project](https://github.com/rozzeexxx/CFG-Group-Assignment/blob/main/Software%20Group%20Project%20Brief.pdf) | Chore Buddy App

Our project is designed to be an interactive, Flask API with a Python user console, to make financial literacy and household responsibilities fun for kids. 

By transforming routine chores into an engaging game-like scenario, our project incentivises children to build positive habits and manage pocket money through a virtual pet companion that grows as tasks are completed.


## Database and Setup

### 1. Installation

Please install the required Python packages using the **requirements.txt** file.

`python -m pip install -r requirements.txt`

### 2. Configure environment variables

Create a file named .env in the project root directory and add your MySQL connection details:


    DB_HOST="localhost"
    DB_PORT="3306"
    DB_USER="your_msql_username"
    DB_PASSWORD="your_mysql_password"
    DB_NAME="group_project"
    API_KEY="your_openweathermap_api_key"  # See Section 5 for more information.

Replace the example values with your own MySQL credentials and OpenWeatherMap API key. Do not commit your .env file to Git. Add .env to your .gitignore file to protect your credentials.

### 3. Test the database connection

Before starting the application, make sure your MySQL server is running.
Run the following command to verify that your MySQL connection details are correct:

`python db_utils.py`

If connection is succesful, you should see the following:

`Successfully connected to MySQL!`

At this stage, the connection does not specify a database because the group_project database has not yet been created.

### 4. Create the database and tables

Once the MySQL connection has been verified, run:

`python creating_database.py`

This creates the group_project database if it doesn't already exist and creates the required tables. 
Once the database had been created, please open config.py and uncomment the following configuration:

`"database": os.getenv("DB_NAME")` 

This ensures that the application connects to the group_project database.

### 5. Set up the pet mood feature

The pet mood feature requires an API key from OpenWeatherMap.

    1. Please create an account at OpenWeatherMap.
    2. Sign in and go to your API keys page: API Keys.
    3. Obtain your API key. New keys may take some time to become active.
    4. Add the key to your .env file using the API_KEY variable described above.

The application uses the OpenWeatherMap API to retrieve weather information for the location stored in the child's database record. The current weather condition is then used to determine the pet's mood.

### 6. Run Flask application

Once these steps are complete, you can start the Flask application by running `python app.py` in a separate terminal.

### 7. Run the user console

You're finally ready to interact with our app!

Make sure the Flask app is running in a separate terminal then run `python main.py`.

We have dummy data for you to log in to, so the parent's log in ID is '1' (Amanda), with two children accounts IDs 1 and 2.

Ralph is ID 1, he has an existing pet on the starter stage, 10 completed chores, and 4 existing repeated chores on the account.

Winston is ID 2, he has no activity or pet.

Or you can register and create your own parent and child accounts!

From there you can select menu options, switch user, or quit.

## Testing

To run all 69 tests
`python -m unittest -v`

<img width="1222" height="651" alt="Screenshot 2026-11-08 162110" src="https://github.com/user-attachments/assets/7180f8bb-1f08-4d88-9c66-124c09d4fc64" />

## Directory Structure:

`image` - Chorebuddy banner

`.gitignore` - Makes sure .env is not committed to Github

`README.md` - The README for this project

`app.py` - Flask API routes

`classes.py` - Classes for Parent, Child, Pet, and Petstage

`config.py` - Loads credentials from a .env file and stores configurations

`creating_database.py` - Creates the database with tables, seed data, and dummy data

`db_utils.py` - Our MySQL queries

`main.py` - User console

`requirements.txt` - Imports needed to run

`schema.sql` - Database schema used to create the python script `creating_database.py`

`test_app.py` - All our app route tests

`test_classes.py` - Our classes tests

`test_db_utils.py` - Our MySQL tests

`weather_utils.py` - External API integration with OpenWeatherMap, returns pet status

## Team Contributions:

Everyone has contributed to the project regarding planning and even beyond their assigned responsibility to support the project report and helping each other. The main individual contributions are below.

#### Roselle
Pet routes, Pet and PetStage classes regarding Tree and Recursion, and relevant MySQL queries, Parent route for viewing pending completions, user console, Pet and PetStage related tests in all 3 files.
#### Samira
Handled the chore route for deleting a chore with no completion, with respective class methods, MySQL, and tests. Contributed to the user console.
#### Daisy
Planned team stand ups, presentation, and documentation, Completion route, Parent class method for reviewing the chore and relevant MySQL queries, Parent app and MySQL tests for these completed.
#### Mikayla
Completed class tests for reviewing a chore
#### Lina
Add parent route, with relevant class method and MySQL in the respective files, app tests completed
#### Orsi
Child routes and Pet status routes completed with classes, MySQL, and tests completed in the respective files. External API integration handled in weather_utils.py. Created the database with Medha.
#### Medha
Completed the rest of the Chore routes along with the class methods, MySQL, and testing using thunder client. Created the database with Orsi.
