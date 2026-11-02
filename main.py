""" User interface, main loop for user interaction with the app """
import requests
from tabulate import tabulate

def send_request_to_endpoint(method, endpoint, args=None):
    """ this is a helper function to send a request to the endpoint that handles http and request exceptions 
        How to call example: result = send_request_to_endpoint("post", f"pet/{user_id}/create, {"pet_name": name})
    """
    try:
        # request method adapted from w3schools
        response = requests.request(method.upper(),f"http://127.0.0.1:5000/{endpoint}", json=args)
        # if the status code is 409, 400, 404, or 500 it'll show the error message the route sent
        if response.status_code in [400, 409, 404, 500]:
            error = response.json().get("error")
            if error is None:
                error = response.json().get("message")
            print(error)
            # returns nothing
            return
        # raises for other errors, returns nothing in the exception blocks
        response.raise_for_status()
        result = response.json()
        # returns the result to be used
        return result
    except requests.exceptions.HTTPError as error:
        print(f"Something went wrong: {error}")
        return
    except requests.exceptions.RequestException as error:
        print(f"Could not connect: {error}")
        return

#-------------------------- Parent menu methods
def add_chore(user_id):
    """allows a parent to assign a chore to their child"""
    while True:
        # check it's a number, and that it's a registered child to their account
        try:
            child_id = int(input("What is your child's id number?: "))
        except ValueError:
            print("This should be a number")
            continue
        child = send_request_to_endpoint("get", f"child/{child_id}")
        if child is None:
            continue
        # checks if the child's parent_id is the user's
        if child["parent_id"] != user_id:
            print("That child isn't registered on your account")
            continue
        break

    chore_name = input("What chore would you like to assign to them?: ")

    while True:
        # checks this is a number
        try:
            chore_value = float(input("How much money should your child earn for completing this chore?: "))
        except ValueError:
            print("This should be a number")
            continue
        break

    response = send_request_to_endpoint("post", 'chores', {
            "parent_id": user_id,
            "chore_name": chore_name,
            "chore_value": chore_value,
            "assigned_child_id": child_id
        }
    )
    # if request failed return
    if response is None:
        return
    print(response["message"])

def delete_chore(user_id):
    """ this function checks the child belongs to this parent, and shows the active chores available to delete, then deletes """
    while True:
        # check it's a number, and that it's a registered child to their account
        try:
            child_id = int(input("What is your child's id number?: "))
        except ValueError:
            print("This should be a number")
            continue
        child = send_request_to_endpoint("get", f"child/{child_id}")
        if child is None:
            continue
        # checks if the child's parent_id is the user's
        if child["parent_id"] != user_id:
            print("That child isn't registered on your account")
            continue
        break
    # calls the see_active_chores method to print a table of child's incomplete chores
    chores = see_active_chores(child_id)
    # same as complete_chores, makes sure the parent inputs a valid chore id
    if not chores:
        return
    # getting a list of chore ids to validate the user's option
    valid_chore_ids = [row["chore_id"] for row in chores]
    while True:
        try:
            chore_id = int(input("Enter the id of the chore you want to delete: "))
        except ValueError:
            print("This should be a number")
            continue
        if chore_id in valid_chore_ids:
            break
        print("Please choose a valid option")

    # sends chore_id to the endpoint
    response = send_request_to_endpoint("delete", f'chores/{chore_id}')
    # if request failed, return
    if response is None:
        return
    print(response["message"])

def review_chore(user_id):
    """ this method lets the parent approve or reject a child's completed chore """
    # need to include a check for numbers being inputted, and that the child id is valid and belongs to the parent (will write reusable function)  
    child_id = int(input("What is your child's id number?: "))
    # once pending completions route is done will print this as a table for the parent
    completion_id = int(input("What is the completion ID of the chore you want to review?: "))
    status = input("Would you like to approve or reject this chore?\n'approved' or 'rejected': ").lower().strip()

    response = send_request_to_endpoint("post", f'completions/{completion_id}/review',{"status": status})
    if response is None:
        return
    print(response["message"])

#-------------------------- Child menu methods

def create_pet(user_id):
    """ creates the child's pet if they haven't done so """
    name = input("What would you like to name your kitten?: ").strip()
    result = send_request_to_endpoint("post", f"pet/{user_id}/create", {"pet_name": name})
    if result is None:
        return
    print(result["message"])
    return result["pet_id"]

def get_futures(user_id):
    """calls the future endpoint and shows future evolutions as a table"""
    future_stages = send_request_to_endpoint("get", f"pet/{user_id}/future")
    if not future_stages:
        return
    # printing this out in a table format using the tabulate method from pypi.org.
    table = [[row["stage_id"], row["stage_name"], row["theme"], row["chores_required"]] for row in future_stages]
    print(tabulate(table, headers=["ID", "Name", "Theme", "Chores Required"]))
    return future_stages

def evolve_pet(user_id):
    """ evolves the pet as long as it meets the criteria """
    future_stages = get_futures(user_id)
    if not future_stages:
        return
    # checking they've entered a number
    try:
        stage_id = int(input("Enter the id number of the stage you want to evolve to: "))
    except ValueError as error:
        print(f"You need to enter a number: {error}")
        return
    result = send_request_to_endpoint("post", f"pet/{user_id}/evolve", {"next_stage_id": stage_id})
    if result is None:
        return
    print(f'{result["message"]} You now have a {result["stage_name"]}.')

def see_active_chores(user_id):
    """ calls the chores endpoint to get all the child's active chores """
    chores = send_request_to_endpoint("get", f'child/{user_id}/chores')
    # if request failed, return
    if chores is None:
        return
    # if there's no chores, let child know and return
    if not chores:
        print("You have no chores")
        return

    # shows the chores as a table
    table = [[row["chore_id"], row["chore_name"], row["chore_value"]] for row in chores]
    print(tabulate(table, headers=["ID", "Chore", "Value"]))
    return chores

def complete_chore(user_id):
    """ this is called when the child wants to mark an active chore as complete """
    chores = see_active_chores(user_id)
    if not chores:
        return
    # getting a list of chore ids to validate the user's option
    valid_chore_ids = [row["chore_id"] for row in chores]
    while True:
        try:
            chore_id = int(input("Enter the id of the chore you've completed: "))
        except ValueError:
            print("This should be a number")
            continue
        if chore_id in valid_chore_ids:
            break
        print("Please choose a valid option")

    # sends chore_id and child_id to the complete endpoint
    response = send_request_to_endpoint("post", f'chores/{chore_id}/complete', {"child_id": user_id})
    if response is None:
        return
    print(response["message"])

def get_balance(user_id):
    """ sends child_id to the summary endpoint to get the balance and chore count """
    summary = send_request_to_endpoint("get", f'child/{user_id}/summary')
    if summary is None:
        return
    print(f"The balance is {summary["balance"]:.2f}, and {summary["completed_chores"]} chores have been completed.")

#------------------------------------- Menus

def login_menu():
    while True:
        role = input("Are you a parent or a child? Type 'parent', or 'child' ").lower().strip()
        if role not in (['parent', 'child']):
            print("Please type 'parent' or 'child'")
            continue
        try:
            user_id = int(input("What is your id?: "))
            if role == 'child':
                child = send_request_to_endpoint("get", f"child/{user_id}")
                if child is None:
                    continue
            return user_id, role
        except ValueError:
            print("Login failed, please enter a valid number")            

def register_menu():
    while True:
        parent_name = input("What is your name?: ")
        if not parent_name.isalpha():
            print("Please enter a valid name with no numbers or characters")
            continue
        # will call create parent endpoint then returns role and user_id

def parent_menu(user_id):
    while True:
        action = input("""
            What would you like to do?
            1: Add a child 
            2: Add a chore
            3: Delete a chore that hasn't been completed
            4: See pending chores for approval
            5: Approve or reject a pending chore
            6: See a child's balance
            7: Log out
            8: Quit\n:""")

        if action == "1":
            child_name = input("What is their name?: ")
            location = input("What town do they live in?: ")
            # will just need parent_id, child_name, location to add child to send to endpoint for DB

        if action == "2":
            add_chore(user_id)
        
        if action == "3":
            delete_chore(user_id)

        if action == "4":
            # awaiting route completion
            child_id = int(input("What is your child's id number?: "))

        if action == "5":
            review_chore(user_id)

        if action == "6":
            # will need usual checks that i need a reusable function for
            child_id = int(input("What is your child's id number?: "))

            get_balance(child_id)

        if action == "7":
            return

        if action == "8":
            return "quit"

def child_menu(user_id):
    while True:
        action = input("""
        What would you like to do?
        1: See your chores
        2: Mark a chore as complete
        3: See your balance
        4: Create your pet if you haven't already
        5: See what your pet could become
        6: See what your pet is doing
        7: Evolve your pet
        8: Switch user
        9: Quit""")

        if action == "1":
            see_active_chores(user_id)

        if action == "2":
            complete_chore(user_id)

        if action == "3":
            get_balance(user_id)

        if action == "4":
            pet_id = create_pet(user_id)

        if action == "5":
            get_futures(user_id)

        if action == "6":
            """ gets the pet's status from the status endpoint """
            status = send_request_to_endpoint("get", f'pet/{user_id}/status')
            if status is None:
                continue
            print(status["sleep_message"])
            print(f"It's feeling {status["mood"].lower()}")

        if action == "7":
            evolve_pet(user_id)

        if action == "8":
            return 

        if action == "9":
            return "quit"


#-------------------------------------- Main loop

while True:
    """ main loop """
    print("Welcome to Chore Buddy\n")
    action = input("What would you like to do? Login, Register (new parent), or Quit?: ").lower().strip()
    if action == "quit":
        print("Goodbye!")
        break
    elif action == "login":
        user_id, role = login_menu()
    elif action == "register":
        user_id, role = register_menu()
    else:
        print("Please type login, register, or quit")
        continue

    # menu options divided into parent and child so they can perform multiple actions in one session
    if role == "parent":
        next_action = parent_menu(user_id)
    elif role == "child":
        next_action = child_menu(user_id)

    if next_action == "quit":
        print("Goodbye!")
        break
    else:
        continue

    