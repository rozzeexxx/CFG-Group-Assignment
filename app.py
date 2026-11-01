""" this is where our endpoints live """

from flask import Flask, jsonify, request
import db_utils
from classes import PetStage
import mysql.connector

# Imports for the child routes and to be able to determine the pet's mood.
from db_utils import fetch_child_by_id, fetch_chores_for_child
from db_utils import get_child_balance, get_chore_count
from db_utils import get_pet_with_child_city
from weather_utils import getting_coordinates, getting_weather, pet_mood
from classes import Child, Parent, Pet

app = Flask(__name__)

# Flask sorts JSON keys alphabetically by default in some configurations. I would like to have them back in the order in which they are written.
app.json.sort_keys = False

@app.route('/')
def home():
    return jsonify("Welcome to Chore Buddy!")

""" Parent routes - Lina """
# /parents create a parent - Lina

# /parents/<id>/pending list completed chores awaiting review - Lina


""" Children routes - Mikayla & Orsi """
# /children create a child - Mikayla


# /children/<id>/chores list child's chores - Orsi

# Returns a child with a specified ID.
# Route: '/child/<int:child_id>'
@app.route('/child/<int:child_id>')
def get_child_by_id(child_id):

    child_data = fetch_child_by_id(child_id)
    
    if not child_data:
        return jsonify({"message": "Child is not found."}), 404

    # Create a child object.
    child = Child(
        child_data["child_id"],
        child_data["child_name"],
        child_data["parent_id"],
        child_data["location"]
    )
    
    return jsonify({
        "child_id": child.child_id,
        "child_name": child.child_name,
        "parent_id": child.parent_id,
        "location": child.location
    }), 200



# Returns a list of chores assigned to the child with the specified ID. 
# Route: '/child/<int:child_id>/chores'
@app.route('/child/<int:child_id>/chores')
def get_all_chores_for_child(child_id):

    # First check if the child exists.
    child_data = fetch_child_by_id(child_id)

    if not child_data:
        return jsonify({"message": "Child is not found."}), 404


    # Create a child object.
    child = Child(
        child_data["child_id"],
        child_data["child_name"],
        child_data["parent_id"],
        child_data["location"]
    )

    # Return all the chores of the child.
    result = fetch_chores_for_child(child.child_id)
    return jsonify(result), 200

# Returns balance and number of chores completed by the specified child.
@app.route('/child/<int:child_id>/summary')
def get_balance_and_chores_completed(child_id):

    child_data = fetch_child_by_id(child_id)

    if not child_data:
        return jsonify({"message": "Child is not found."}), 404

    child = Child(
        child_data["child_id"],
        child_data["child_name"],
        child_data["parent_id"],
        child_data["location"]
    )

    balance = get_child_balance(child.child_id)
    chore_count = get_chore_count(child.child_id)

    return jsonify({
        "child_id": child.child_id,
        "balance": str(balance), # It preserves the decimal representation.
        "completed_chores": chore_count
    }), 200
    



""" Chores routes - Samira & Medha """


# This route allows a parent to create a new chore for one of their children.
@app.route('/chores', methods=['POST'])
def add_chore():
    user_input = request.get_json()
    parent_id = user_input.get("parent_id")
    chore_name = user_input.get("chore_name")
    chore_value = user_input.get("chore_value")
    assigned_child_id = user_input.get("assigned_child_id")

    # The parent's name isn't needed for this action, so the object is built from the ID supplied in the request.
    parent = Parent(parent_id, None)

    try:
        new_chore_id = parent.add_chore(chore_name, chore_value, assigned_child_id)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    return jsonify({"message": "Chore created successfully", "chore_id": new_chore_id}), 201


# /chores/<id> parent deletes a chore that hasn't been completed - Samira

# This route allows a parent to delete a chore if it has no completion history.

@app.route('/chores/<int:chore_id>', methods=['DELETE'])
def delete_chore(chore_id):
    try:
        # Check if the chore exists in the database
        chore = db_utils.fetch_one_query(
            "SELECT chore_id FROM Chore WHERE chore_id = %s",
            (chore_id,)
        )

        # If the chore does not exist, return a 404 error
        if chore is None:
            return jsonify({"error": "Chore not found"}), 404

        # Check if the chore has any completion history
        completion = db_utils.fetch_one_query(
            "SELECT completion_id FROM ChoreCompletion WHERE chore_id = %s",
            (chore_id,)
        )

        # If the chore has completion history, prevent deletion
        if completion is not None:
            return jsonify({
                "error": "Cannot delete a chore with completion history"
            }), 409

        # Delete the chore from the database
        db_utils.modify_query(
            "DELETE FROM Chore WHERE chore_id = %s",
            (chore_id,)
        )

        # Return a success message if the chore is deleted
        return jsonify({
            "message": "Chore deleted successfully"
        }), 200

    # Handle database errors without crashing the route
    except mysql.connector.Error:
        return jsonify({"error": "Database error"}), 500


# This route allows a child to mark a chore as complete, pending the parent's approval.
@app.route('/chores/<int:chore_id>/complete', methods=['POST'])
def complete_chore(chore_id):
    user_input = request.get_json()
    child_id = user_input.get("child_id")

    child_data = fetch_child_by_id(child_id)
    if not child_data:
        return jsonify({"message": "Child is not found."}), 404

    child = Child(child_data["child_id"], child_data["child_name"], child_data["parent_id"], child_data["location"])

    try:
        new_completion_id = child.complete_chore(chore_id)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    return jsonify({"message": "Chore marked as complete, awaiting approval", "completion_id": new_completion_id}), 201


""" Completion route - Daisy """

# /completions/<id>/review - parent approves and pays, or rejects a completion - Daisy
@app.route('/completions/<int:completion_id>/review', methods=['POST'])
def review_chore_route(completion_id):
    user_input = request.get_json()
    status = user_input.get("status") if user_input else None 

    try: 
        # Calling the Parent class method 
        Parent.review_chore(completion_id, status)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except Exception as error:
        return jsonify({"error": "An internal error has occured"}), 500

    return jsonify({"message": f"Chore {completion_id} is {status}"}), 200 

""" Pet routes - Roselle & Orsi """
stages, starting_stage = PetStage.build_tree()

@app.route('/pet/<int:child_id>/create', methods = ["POST"])
def pet_creation(child_id):
    """ This endpoint is called to create the child's pet """
    user_input = request.get_json()
    pet_name = user_input.get("pet_name")
    try:
        pet = Pet.create(pet_name, child_id, starting_stage.id)
    except ValueError as error:
        # this exception catches the invalid name error
        return jsonify({"error": str(error)}), 400
    except mysql.connector.IntegrityError:
        # this exception catches if the child already has a pet since they can only have one
        return jsonify({"error": 'You already have a pet'}), 409
    else:
        return jsonify({"message": f'Your kitten {pet_name} has been born!',"pet_id": pet.id}), 201

@app.route('/pet/<int:child_id>/future', methods = ["GET"])
def future_stages(child_id):
    """ This route is called to show the user all the future options for evolutions on their pet """
    pet = Pet.load(child_id)
    if pet is None:
        return jsonify({"error": 'You do not have a pet'}), 404
    current_stage = stages[pet.current_stage_id]
    futures_object = PetStage.get_future_stages(current_stage)
    if not futures_object:
        # using not here because it should return an empty list
        return jsonify({"error": 'There are no more evolutions for this pet'}), 404
    futures_list = []
    for stage in futures_object:
        # as each stage is an Object I need to manually create a dict here from the object attributes to pass through json
        futures_list.append({"stage_id": stage.id,
                             "stage_name": stage.name,
                             "theme": stage.theme,
                             "chores_required": stage.chores_required,
                             "parent_stage_id": stage.parent_stage_id})
    return jsonify(futures_list), 200

@app.route('/pet/<int:child_id>/evolve', methods = ["POST"])
def evolve_pet(child_id):
    """ This endpoint is called to evolve the child's pet """
    pet = Pet.load(child_id)
    if pet is None:
        return jsonify({"error": 'You do not have a pet'}), 404
    user_input = request.get_json()
    next_stage_id = user_input.get("next_stage_id")
    if next_stage_id is None:
        return jsonify({"error": 'You need to select a stage'}), 400
    chore_count = db_utils.get_chore_count(child_id)
    try:
        pet = Pet.evolve_pet(pet, stages, chore_count, next_stage_id)
    except ValueError as error:
        # exception here incase evolve pet fails
        return jsonify({"error": str(error)}), 400
    else:
        return jsonify({"message": 'Your pet has evolved to the next stage!', "stage_name": stages[next_stage_id].name}), 200


# What is the pet doing now (weather API) and pet.is_asleep() function.
# Route : '/pet/<int:pet_id>/status'
@app.route('/pet/<int:pet_id>/status')
def get_pet_status(pet_id):

    # First we need to find the pet and the child's location.
    pet_data = get_pet_with_child_city(pet_id)

    if not pet_data: 
        return jsonify({"message": "Pet is not found."}), 404

    city_name = pet_data["location"]
    
    # Getting the location's coordinates.
    latitude, longitude = getting_coordinates(city_name)

    if latitude is None or longitude is None:
        return jsonify({"message": "Location is not found."}), 404

    # Getting the weather.
    weather = getting_weather(latitude, longitude)
    condition = weather["condition"]

    # Determine the pet's mood.
    mood = pet_mood(condition)

    # Creating a pet object using the required attributes.

    pet = Pet(
        pet_id=pet_data["pet_id"],
        pet_name=pet_data["pet_name"],
        child_id=pet_data["child_id"],
        current_stage_id=pet_data["current_stage_id"]
    )

    # Determine whether the pet is asleep.
    is_asleep = pet.is_asleep()
    
    if is_asleep:
        sleep_message = "The pet is sleeping."
    else:
        sleep_message = "The pet is awake."

    return jsonify({"pet_id": pet_id,
                    "location": city_name,
                    "mood": mood,
                    "sleep_message": sleep_message}), 200


    
# To be able to run it:  
if __name__ == "__main__":
    app.run(debug=True)
