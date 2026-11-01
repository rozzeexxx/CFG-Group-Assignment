""" User interface, main loop for user interaction with the app """
import requests
from tabulate import tabulate

def start_menu():
    """ logging in using id or creating a new parent
        known limitation that anyone can log in if they know the id
        if we have time we could add a log in feature with log in credentials"""
    print("Welcome to Chore Buddy\n")
    while True:
        role = input("Are you a parent or a child? Type 'parent' or 'child': ").lower().strip()
        if role == "parent":
            user_id = input("What is your id? Type 'new' if you're new here: ").lower().strip()
            if user_id == 'new':
                parent_name = input("What is your name?: ")
                pass
            # this should call the app route which does not exist yet- get parent
            else:
                return int(user_id), role
        elif role == "child":
            user_id = int(input("What is your id?: "))
            return user_id, role
        else:
            print("Invalid answer")

def send_request_to_endpoint(method, endpoint, args=None):
    """ this is a helper function to send a request to the endpoint that handles http and request exceptions 
        How to call example: result = send_request_to_endpoint("post", f"pet/{user_id}/create, {"pet_name": "name})
    """
    try:
        # request method adapted from w3schools
        response = requests.request(method.upper(),f"http://127.0.0.1:5000/{endpoint}", json=args)
        # if the status code is 409, 400, or 500 it'll show the error message the route sent
        if response.status_code in [400, 409, 500]:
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

while True:
    user_id, role = start_menu()
    if role == "parent":
        action = input("""
        What would you like to do?
        1: Add a child 
        2: Add a chore
        3: Delete a chore that hasn't been completed
        4: See pending chores for approval
        5: Approve or reject a pending chore
        6: See a child's balance
        7: Log out
        8: Quit""")

        if action == "1":
            child_name = input("What is their name?: ")
            location = input("What town do they live in?: ")
            # will just need parent_id, child_name, location to add child to send to endpoint for DB

        if action == "2":
            child_id = int(input("What is your child's id number?: ")) # this is a limitation as we don't have a get_children route. If we have time we can add this
            chore_name = input("What chore would you like to assign to them?: ")
            chore_value = float(input("How much money should your child earn for completing this chore?: "))

            response = requests.post(
                "http://127.0.0.1:5000/chores",
                json={
                    "parent_id": user_id,
                    "chore_name": chore_name,
                    "chore_value": chore_value,
                    "assigned_child_id": child_id
                }
            )

            print(response.json())

        
        if action == "3":
            chore_id = int(input("What chore do you want to delete?: "))

            response = requests.delete(
                f"http://127.0.0.1:5000/chores/{chore_id}"
            )

            print(response.json())
            

        if action == "4":
            child_id = int(input("What is your child's id number?: "))

        if action == "5":
            child_id = int(input("What is your child's id number?: "))
            completion_id = int(input("What is the completion ID of the chore you want to review?: "))
            status = input("Would you like to approve or reject this chore?: ").lower().strip()

            response = requests.post(
                f"http://127.0.0.1:5000/completions/{completion_id}/review",
                json={
                    "status": status
                }
            )

            print(response.json())

        if action == "6":
            child_id = int(input("What is your child's id number?: "))

            response = requests.get(
                f"http://127.0.0.1:5000/child/{child_id}/summary"
            )

            print(response.json())

        



        


        if action == "7":
            start_menu()
            continue

        if action == "8":
            print("Goodbye!")
            break

    elif role == "child":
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
        9: Quit""")

        if action == "1":
            response = requests.get(
                f"http://127.0.0.1:5000/child/{user_id}/chores"
            )

            print(response.json())

        if action == "4":
            pet_id = create_pet(user_id)

        if action == "5":
            get_futures(user_id)

        if action == "7":
            evolve_pet(user_id)

        if action == "9":
            print("Goodbye!")
            break
