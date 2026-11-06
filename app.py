""" this is where our endpoints live """

from flask import Flask, jsonify, request
import db_utils
import mysql.connector

# Imports for the child routes and to be able to determine the pet's mood.
from db_utils import fetch_child_by_id
from weather_utils import getting_coordinates, getting_weather, pet_mood
from classes import Child, Parent, Pet, PetStage

app = Flask(__name__)

# Flask sorts JSON keys alphabetically by default in some configurations. I would like to have them back in the order in which they are written.
app.json.sort_keys = False

# Tree is built when the file runs
stages, starting_stage = PetStage.build_tree()


@app.route('/')
def home():
    return jsonify("Welcome to Chore Buddy!")    

""" Parent routes - Lina """
# /parents create a parent - Lina

# /parents/<id>/pending list completed chores awaiting review - Lina

@app.route('/parents',methods=['POST'])
def create_parent():
    
    data=request.get_json()
    
    parent_name =data.get('parent_name')
    
    if not parent_name:
        return jsonify({'message':'Missing parent information.'}),400
    parent = Parent.create(parent_name)
    
    return jsonify({
        'message': 'Parent created successfully.',
        'parent_id': parent.parent_id,
        'parent_name': parent.parent_name
    }),201
                


""" Child routes - Mikayla & Orsi """
# /children create a child - Mikayla


# Post method for child creation. 
# Route: '/child'
@app.route('/child', methods=['POST'])
def create_child():

    data = request.get_json()

    child_name = data.get("child_name")
    parent_id = data.get("parent_id")
    location = data.get("location")

    if not child_name or parent_id is None or not location:
        return jsonify({"message": "Missing child information."}), 400

    child = Child.create(child_name, parent_id, location)

    return jsonify({
        "message": "Child created successfully.",
        "child_id": child.child_id,
        "child_name": child.child_name,
        "parent_id": child.parent_id,
        "location": child.location
    }), 201


# Returns a child with a specified ID.
# Route: '/child/<int:child_id>'
@app.route('/child/<int:child_id>')
def get_child_by_id(child_id):

    child = Child.get_child_by_id(child_id)
    
    if not child:
        return jsonify({"message": "Child is not found."}), 404

        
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
    child = Child.get_child_by_id(child_id)

    if not child:
        return jsonify({"message": "Child is not found."}), 404

    # Return all the chores of the child.
    result = child.get_chores() 
    return jsonify(result), 200


# Returns balance and number of chores completed by the specified child.
@app.route('/child/<int:child_id>/summary')
def get_balance_and_chores_completed(child_id):

    child = Child.get_child_by_id(child_id)

    #if not child_data:
    if not child:
        return jsonify({"message": "Child is not found."}), 404

    balance = child.get_balance() 
    chore_count = child.get_chore_count() 

    return jsonify({
        "child_id": child.child_id,
        "balance": float(balance),
        "completed_chores": chore_count
    }), 200
    



#------------------------------------ Chores routes - Samira & Medha 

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
            "SELECT completion_id FROM ChoreCompletion WHERE chore_id = %s LIMIT 1",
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


#--------------------------------------- Completion route - Daisy 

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

#------------------------------------- Pet routes - Roselle & Orsi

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
# Route : '/child/<int:child_id>/pet/status'
@app.route('/child/<int:child_id>/pet/status')
def get_pet_status(child_id):

    # First, retrieve the child using child_id.
    child = Child.get_child_by_id(child_id)

    if not child: 
        return jsonify({"message": "Child is not found."}), 404

    # Retrieve the pet associated with the child.
    pet = Pet.get_pet_by_child_id(child_id)

    if not pet:
        return jsonify({"message": "Pet is not found."}), 404

    # Get the child's location.
    city_name = child.location
    
    # Get the location's coordinates.
    coordinates = getting_coordinates(city_name)

    if isinstance(coordinates, dict) and "error" in coordinates:
        return jsonify({"message": "Location is not found."}), 404

    latitude, longitude = coordinates

    # Retrieve the weather.
    weather = getting_weather(latitude, longitude)

    # This checks whether the dictionary contains a key called "error". (Checks whether the weather API returned an error.)
    if "error" in weather:
        return jsonify(weather), 502

    condition = weather["condition"]

    # Determine the pet's mood.
    mood = pet_mood(condition)

    # Determine whether the pet is asleep.
    is_asleep = pet.is_asleep()
    
    if is_asleep:
        sleep_message = "The pet is sleeping."
    else:
        sleep_message = "The pet is awake."

    return jsonify({"child_id": child_id,
                    "pet_id": pet.id,
                    "location": city_name,
                    "mood": mood,
                    "sleep_message": sleep_message}), 200

#-------------------------------------------- Parent route
# /parents/<id>/pending list completed chores awaiting review - Roselle
@app.route('/parents/<int:parent_id>/children/<int:child_id>/pending', methods = ["GET"])
def view_completed_chores_pending(child_id, parent_id):
    """ This route allows a parent to view a child's list of completed chores that they need to review """
    # Wrapped in try/except since exception handling for child not existing or not belonging to this parent exists in the class file
    try:
        chores = Parent.view_pending_chores_for_approval(child_id, parent_id)
    except ValueError as error:
        return jsonify({"error": str(error)}), 404

    return jsonify(chores), 200
    
# To be able to run it:  
if __name__ == "__main__":
    app.run(debug=True)
