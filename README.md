![ Banner ](images/image.png)
# :memo: [Group Project](https://github.com/rozzeexxx/CFG-Group-Assignment/blob/main/Software%20Group%20Project%20Brief.pdf) | Chore Buddy App

Our project is designed to be an interactive, web-based application, to make financial literacy and household responsibilities fun for kids. 

By transforming routine chores into an engaging game-like scenario, our project incentivises children to build positive habits and manage pocket money through a virtual pet companion that grows as tasks are completed.


## Database Setup

### 1. Install dependencies

Install python-dotenv to load environment variables from your .env file:

pip install python-dotenv

Install requests to send HTTP requests to the OpenWeatherMap API:

python -m pip install requests

### 2. Configure environment variables

Create a file named .env in the project root directory and add your MySQL connection details:


    DB_HOST="your credentials"
    DB_PORT="your credentials"
    DB_USER="your credentials"
    DB_PASSWORD="your credentials"
    DB_NAME=group_project
    API_KEY="your credentials"

Replace the example values with your own MySQL credentials. Do not commit your .env file to Git. Add .env to your .gitignore file to protect your credentials.

### 3. Test the database connection
Run `python db_utils.py` to verify that your MySQL credentials are correct.

### 4. Create the database and tables

Once the connection has been verified, run `python create_database.py`.

This creates the group_project database if it doesn't already exist and creates the required tables. 
Once the database had been created, please uncomment the `database": os.getenv("DB_NAME")` in the config.py file.


### 5. Set up the pet mood feature

The pet mood feature requires an API key from OpenWeatherMap.

    1. Please create an account at OpenWeatherMap.
    2. Sign in and go to your API keys page: API Keys.
    3. Obtain your API key. New keys may take some time to become active.
    4. Add the key to your .env file using the API_KEY variable described above.

The application uses the OpenWeatherMap API to retrieve weather information for the location stored in the child's database record. The current weather condition is then used to determine the pet's mood.

