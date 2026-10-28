""" this is where our endpoints live """

from flask import Flask, jsonify
import db_utils
from classes import PetStage
import mysql.connector


app = Flask(__name__)

@app.route('/')
def home():
    return jsonify("Welcome to Chore Buddy!")

""" Parent routes - Lina """
# /parents create a parent - Lina

# /parents/<id>/pending list completed chores awaiting review - Lina


""" Children routes - Mikayla & Orsi """
# /children create a child - Mikayla


# /children/<id>/chores list child's chores - Orsi

# /children/<id>/balance balance and chores completed - Orsi

""" Chores routes - Samira & Medha """

# /chores parent adds chore - Medha

# /chores/<id> parent deletes a chore that hasn't been completed - Samira

# /chores/<id>/complete child marks chore as complete - Medha

""" Completion route - Daisy """

# /completions/<id>/review - parent approves and pays, or rejects a completion - Daisy

""" Pet routes - Roselle & Orsi """
stages, starting_stage = PetStage.build_tree()

@app.route('/pet/<int:child_id>/create', methods = ["POST"])
def pet_creation(child_id):
    """ This endpoint is called to create the child's pet """
    user_input = request.get_json()
    pet_name = user_input.get("pet_name")
    pet = Pet.create(pet_name, child_id, starting_stage.id)
    return jsonify(f"Your kitten {pet_name} has been born!", pet.id)

@app.route('/pet/<int:child_id>/future', methods = ["GET"])
def future_stages(child_id):
    pet = Pet.load(child_id)
    current_stage = stages[pet.current_stage_id]
    futures_object = PetStage.get_future_stages(current_stage)
    futures_list = []
    for stage in futures_object:
        futures_list.append({"stage"})
    return jsonify(futures_list)

@app.route('/pet/<int:child_id>/evolve', methods = ["POST"])
def evolve_pet(child_id):
    """ This endpoint is called to evolve the child's pet """
    user_input = request.get_json()
    next_stage_id = user_input.get("next_stage_id")
    pet = Pet.load(child_id)
    chore_count = db_utils.get_chore_count(child_id)
    pet = Pet.evolve_pet(pet, stages, chore_count, next_stage_id)
    return jsonify(f"Your pet has evolved!", pet.id)

# /pets<id>/status what the pet is doing right now using weather API and time - Orsi