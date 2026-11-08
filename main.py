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

def input_number(message, number_type):
    """ helper method to retry until user inputs int or float """
    while True:
        # check it's a number
        try:
            number = number_type(input(message))
        except ValueError:
            print("This should be a number")
            continue
        return number

def select_child(user_id):
    """ this function calls the child/id route to validate it's a registered child, then checks the user_id = parent_id"""
    while True:
        child_id = input_number("What is your child's id number? To leave, type '0': ", int)
        if child_id == 0:
            return 0
        child = send_request_to_endpoint("get", f"child/{child_id}")
        if child is None:
            continue
        # checks if the child's parent_id is the user's
        if child["parent_id"] != user_id:
            print("That child isn't registered on your account")
            continue
        return child_id

#-------------------------- Parent menu methods
def add_child(user_id):
    """ allows a parent to add a child linked to their account """
    child_name = input("What is their name?: ").strip()
    location = input("What city do they live in?: ").strip()

    response = send_request_to_endpoint("post", "child", {"child_name": child_name, "parent_id": user_id, "location": location})
    if response is None:
        return
    print(f'{response["message"]}\nAccount created for {response["child_name"].title()}, their ID is {response["child_id"]}. Make sure to remember this.')

def add_chore(user_id):
    """allows a parent to assign a chore to their child"""
    child_id = select_child(user_id)
    if child_id == 0:
        print("No child was selected.")
        return
    chore_name = input("What chore would you like to assign to them?: ").strip()
    chore_value = input_number("How much money should your child earn for completing this chore?: £", float)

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
    child_id = select_child(user_id)
    if child_id == 0:
        print("No child was selected.")
        return
    # calls the see_active_chores method to print a table of child's incomplete chores
    chores = see_active_chores(child_id)
    # same as complete_chores, makes sure the parent inputs a valid chore id
    if not chores:
        return
    
    # getting a list of chore ids to validate the user's option
    valid_chore_ids = [row["chore_id"] for row in chores]
    while True:
        chore_id = input_number("Enter the id of the chore you want to delete: ", int)
        if chore_id in valid_chore_ids:
            break
        print("Please choose a valid option")

    # sends chore_id to the endpoint
    response = send_request_to_endpoint("delete", f'chores/{chore_id}')
    # if request failed, return
    if response is None:
        return
    print(response["message"])

def pending_completed_chores(user_id):
    """ this method lets a parent view all the child's completed chores awaiting review by them """
    child_id = select_child(user_id)
    if child_id == 0:
        print("No child was selected.")
        return
    chores = send_request_to_endpoint("get", f'parents/{user_id}/children/{child_id}/pending')
    if not chores:
        print("No chores awaiting review")
        return
    table = [[row["completion_id"], row["chore_name"], f"£{float(row["chore_value"]):.2f}", row["completed_at"]] for row in chores]
    print(tabulate(table, headers=["ID", "Chore", "Value", "Date and time completed"]))
    return chores

def review_chore(user_id):
    """ this method lets the parent approve or reject a child's completed chore
        validation checks for correct options being inputted against completion IDs and review status"""
    chores = pending_completed_chores(user_id)
    if not chores:
        return None
    valid_completion_ids = [row["completion_id"] for row in chores]
    while True:
        completion_id = input_number("What is the ID of the chore you want to review?: ", int)
        if completion_id in valid_completion_ids:
            break
        print("Please choose a valid option")
    while True:
        status = input("Would you like to approve or reject this chore?\nType 'approved','rejected', or '0' to go back: ").lower().strip()
        if status == "0":
            return None
        if status in ['approved', 'rejected']:
            break
        print("Please input a valid option") 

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
    stage_id = input_number("Enter the id number of the stage you want to evolve to: ", int)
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
    table = [[row["chore_id"], row["chore_name"], f"£{float(row["chore_value"]):.2f}"] for row in chores]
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
        chore_id = input_number("Enter the id of the chore you've completed: ", int)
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
    print(f"The balance is {summary['balance']:.2f}, and {summary['completed_chores']} chores have been completed.")

#------------------------------------- Menus

def register_menu():
    """ This method is for registering a new parent """
    while True:
        parent_name = input("What is your name?: ").strip()
        if not parent_name.isalpha():
            print("Please enter a valid name with no numbers or characters")
            continue
        else:
            break
    response = send_request_to_endpoint("post", 'parents', {"parent_name": parent_name})
    if not response:
        return
    print(f"Your account has been created, your ID is {response["parent_id"]}. Keep a note of this to log in")
    return response["parent_id"], "parent"

def login_menu():
    while True:
        role = input("Are you a parent or a child? Type 'parent', 'child', or 'back' to leave: ").lower().strip()
        if role == 'back':
            break
        if role not in (['parent', 'child']):
            print("Please type 'parent', 'child' or 'back'")
            continue
        while True:
            user_id = input_number("What is your id? Type 0 to go back: ", int)
            if user_id == 0:
                break
            if role == 'child':
                child = send_request_to_endpoint("get", f"child/{user_id}")
                if child is None:
                    continue
            return user_id, role

def parent_menu(user_id):
    while True:
        action = input("""
            What would you like to do?
            1: Add a child 
            2: Add a repeating chore
            3: Delete a chore that hasn't been completed
            4: See pending chores for approval
            5: Approve or reject a pending chore
            6: See a child's balance
            7: Log out
            8: Quit\n:""")

        if action == "1":
            add_child(user_id)

        elif action == "2":
            add_chore(user_id)
        
        elif action == "3":
            delete_chore(user_id)

        elif action == "4":
            pending_completed_chores(user_id)

        elif action == "5":
            review_chore(user_id)

        elif action == "6":
            # shows the child's balance as long as it's linked to their account
            child_id = select_child(user_id)
            if child_id == 0:
                continue
            get_balance(child_id)

        elif action == "7":
            return

        elif action == "8":
            return "quit"

        else:
            print("Please enter the number of your choice.")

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
        8: Log out
        9: Quit\n:""")

        if action == "1":
            see_active_chores(user_id)

        elif action == "2":
            complete_chore(user_id)

        elif action == "3":
            get_balance(user_id)

        elif action == "4":
            create_pet(user_id)

        elif action == "5":
            get_futures(user_id)

        elif action == "6":
            """ gets the pet's status from the status endpoint """
            status = send_request_to_endpoint("get", f'child/{user_id}/pet/status')
            if status is None:
                continue
            print(status["sleep_message"])
            print(f"It's feeling {status["mood"].lower()}")

        elif action == "7":
            evolve_pet(user_id)

        elif action == "8":
            return 

        elif action == "9":
            return "quit"

        else:
            print("Please enter the number of your choice.")


#-------------------------------------- Main loop

while True:
    print("Welcome to Chore Buddy\n")
    action = input("What would you like to do? Login, Register a new parent, or Quit?: ").lower().strip()
    if action == "quit":
        print("Goodbye!")
        break
    elif action == "login":
        result = login_menu()
        if result is None:
            continue
        user_id, role = result
    elif action == "register":
        result = register_menu()
        if result is None:
            continue
        user_id, role = result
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

    
