![ Banner ](images/image.png)
# :memo: [Group Project](https://github.com/rozzeexxx/CFG-Group-Assignment/blob/main/Software%20Group%20Project%20Brief.pdf) | Chore Buddy App

Our project is designed to be an interactive, web-based application, to make financial literacy and household responsibilities fun for kids. 

By transforming routine chores into an engaging game-like scenario, our project incentivises children to build positive habits and manage pocket money through a virtual pet companion that grows as tasks are completed.


## Database Setup

### 1. Install dependencies

Install python-dotenv to load environment variables from your .env file:

pip install python-dotenv

### 2. Configure environment variables

Create a file named .env in the project root directory and add your MySQL connection details:


    DB_HOST="your credentials"
    DB_PORT="your credentials"
    DB_USER="your credentials"
    DB_PASSWORD="your credentials"
    DB_NAME=group_project

Replace the example values with your own MySQL credentials. Do not commit your .env file to Git. Add .env to your .gitignore file to protect your credentials.

### 3. Test the database connection
Run `python db_utils.py` to verify that your MySQL credentials are correct.

### 4. Create the database and tables

Once the connection has been verified, run:

`python create_database.py`

This creates the group_project database if it doesn't already exist and creates the required tables.



## Team Members & Contributions
**Lina**
- Great effort from the team so far – looking forward to delivering the product over the next few weeks!

**Orsolya**
- Agreed! Excited to see it all come together over the next few weeks!

**Samira**
- Happy to be part of the team and excited to see our project take shape!

