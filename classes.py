""" classes live here with their methods, for the sql part of the queries they live in db_utils"""
import db_utils
from db_utils import get_connection
from datetime import datetime, time # Used in the Pet class.
from db_utils import select_pending_completions, approve_completion_and_pay, reject_completion 


class Parent:
    def __init__(self, parent_id, parent_name):
        self.parent_id = parent_id
        self.parent_name = parent_name
        
# Creates a new parent in the database after adding parent route
    @staticmethod
    def create(parent_name):
        parent_id=db_utils.insert_parent(parent_name)
        return Parent(parent_id,parent_name)

    def add_chore(self, chore_name, chore_value, assigned_child_id):
        """creates a new chore for one of this parent's children, as long as the chore is named, the child belongs to this parent and the value is above £0"""
        if not chore_name:
            raise ValueError("Invalid chore name")
        if chore_value is None or chore_value <= 0:
            raise ValueError("Chore value must be greater than £0")

        child_data = db_utils.fetch_child_by_id(assigned_child_id)
        if not child_data or child_data["parent_id"] != self.parent_id:
            raise ValueError("This child does not belong to this parent")

        new_chore_id = db_utils.insert_chore(chore_name, chore_value, self.parent_id, assigned_child_id)
        return new_chore_id

    # Calls the database to fetch all chores waiting for approval from a parent
    @staticmethod
    def get_pending_completions(parent_id):
        """Selects all pending completed chores for the parent to review"""
        return db_utils.select_pending_completions(parent_id)

    # Makes sure a chore has been completed (e.g. the record exists) before proceeding
    @staticmethod
    def review_chore(completion_id, status):
        """Reviews when a chore is complete: Selects it first, then will either approve and pay, or reject the chore, based on the status"""
        completion = db_utils.select_completion(completion_id)
        if not completion:
            raise ValueError("Not found: Chore not complete") 
        # Branches based on whether the parent has approved or rejected the chosen chore
        if status == 'approved':
            # Approves updated status to 'approved' AND records the payment transaction in one step
            return db_utils.approve_completion_and_pay(completion_id)
        elif status == 'rejected':
            # If the chore is rejected, the completion status will change to 'rejected' 
            return db_utils.reject_completion(completion_id)
        else:
            raise ValueError("Invalid status. A chore must be either 'approved' or 'rejected'. ")

    @staticmethod
    def view_pending_chores_for_approval(child_id, parent_id):
        """This gets all the completed chores by the child awaiting approval from the parent
           It filters them by the pending status in the ChoreCompletion table"""
        child_data = db_utils.fetch_child_by_id(child_id)
        if not child_data or child_data["parent_id"] != parent_id:
            raise ValueError("Child not found for this parent")
        return db_utils.get_pending_chores(child_id)

class Child:

    def __init__(self, child_id, child_name, parent_id, location):
        self.child_id = child_id
        self.child_name = child_name
        self.parent_id = parent_id
        self.location = location

    # Creates a new child in the database.
    @staticmethod
    def create(child_name, parent_id, location):

        child_id = db_utils.insert_child(
            child_name, parent_id, location
        )

        return Child(child_id, child_name, parent_id, location)

    
    # Retrieves a child by ID and creates a Child object. Avoiding code repetition.
    @staticmethod
    def get_child_by_id(child_id):

        child_data = db_utils.fetch_child_by_id(child_id)

        if not child_data:
            return None

        return Child(
            child_data["child_id"],
            child_data["child_name"],
            child_data["parent_id"],
            child_data["location"]
        )

    # Returns all chores assigned to the child.
    def get_chores(self):
        return db_utils.fetch_chores_for_child(self.child_id)
    
    # Returns the number of approved chores completed by the child.
    def get_chore_count(self):
        return db_utils.get_chore_count(self.child_id)
    
    # Returns the current balance of the child.
    def get_balance(self):
        return db_utils.get_child_balance(self.child_id)

    def complete_chore(self, chore_id, status=None):
        """marks a chore as complete, pending the parent's approval"""
        chore = db_utils.select_chore(chore_id)
        if not chore:
            raise ValueError("Chore not found")
        if chore["assigned_child_id"] != self.child_id:
            raise ValueError("This chore is not assigned to this child")
        if not chore["is_active"]:
            raise ValueError("This chore is not active")

        new_completion_id = db_utils.insert_completion(chore_id, self.child_id, status)
        return new_completion_id

class Pet:
    def __init__(self, pet_id, pet_name, child_id, current_stage_id):
        self.id = pet_id
        self.name = pet_name
        self.child_id = child_id
        self.current_stage_id = current_stage_id

    def is_asleep(self):
    # Get the current time.
        current_time = datetime.now().time()

        return current_time >= time(22, 0) or current_time < time(6, 0)

    @staticmethod
    def create(pet_name, child_id, current_stage_id):
        """ create new pet in the database for child as long as it's not blank """
        if not pet_name:
            raise ValueError("Invalid name")
        # insert pet method in db_utils returns pet_id
        new_pet_id = db_utils.insert_pet(pet_name, child_id, current_stage_id)
        # returns pet as an object
        return Pet(new_pet_id, pet_name, child_id, current_stage_id)


    # Retrieve a pet using the child's ID.
    @staticmethod
    def get_pet_by_child_id(child_id):
        
        pet_data = db_utils.fetch_pet_by_child_id(child_id)

        if not pet_data:
            return None

        return Pet(
            pet_data["pet_id"],
            pet_data["pet_name"],
            pet_data["child_id"],
            pet_data["current_stage_id"]
        )

    @staticmethod
    def load(child_id):
        """ grabs the child's pet from DB and converts from dict to an object """
        pet_data = db_utils.select_pet(child_id)
        # if the child has no pet, return None
        if pet_data is None:
            return None
        # returns pet as a pet object
        return Pet(pet_data["pet_id"], pet_data["pet_name"], pet_data["child_id"], pet_data["current_stage_id"])

    def evolve_pet(self, stages, chore_count, next_stage_id):
        """ evolves child's pet to next stage provided it's available and chore count conditions are met """
        # grabs the whole current stage for this pet object
        current_stage = stages[self.current_stage_id]
        # exception for if the chosen next_stage_id isn't in the tree
        if next_stage_id not in stages:
            raise ValueError("This stage does not exist")
        # grabs the whole next stage for this pet object
        next_stage = stages[next_stage_id]
        # if the next stage isn't in this current stage's list of children, raise exception
        if next_stage not in current_stage.children:
            raise ValueError("That stage isn't available")
        # if the chore count is enough, update the child's pet to the next stage in both the database and current object
        if chore_count >= next_stage.chores_required:
            db_utils.update_stage(self.id, next_stage_id)
            self.current_stage_id = next_stage_id
            return self
        else:
        # otherwise if not enough chores raise exception
            raise ValueError(f"You need to complete {next_stage.chores_required - chore_count} more chores to evolve.")

class PetStage:
    def __init__(self, stage_id, stage_name, theme, chores_required, parent_stage_id):
        self.id = stage_id
        self.name = stage_name
        self.theme = theme
        self.chores_required = chores_required
        self.parent_stage_id = parent_stage_id
        self.parent = None
        self.children = []

    # Tree structure methods adapted from Code with Josh on Youtube
    def add_child(self, child_node):
        """ add child to current object """
        if child_node is None:
            raise ValueError("There should be a value")
        # links this stage as the child's parent
        child_node.parent = self
        # adds child node to this stage's list of children
        self.children.append(child_node)

    def is_root(self):
        """ starting stage which has no parent_stage_id, returns True """
        # if there's no parent, this is the starter stage
        return self.parent_stage_id is None

    def is_leaf(self):
        """ last stage of evolution with no children, returns True """
        # if there's no children, this is the last stage
        return len(self.children) == 0

    @staticmethod
    def build_tree():
        """builds and returns the evolution tree linking parent to children as a dictionary"""
        db_stages = db_utils.select_all_evolutions()
        stages = {}
        for current_row in db_stages:
            # turning each row in the dict into an object then adding to a dictionary for easy lookup
            node = PetStage(current_row["stage_id"],
                            current_row["stage_name"],
                            current_row["theme"],
                            current_row["chores_required"],
                            current_row["parent_stage_id"])
            stages[node.id] = node

        starting_stage = None
        for node in stages.values():
            # if the stage is the starter stage, set it in a variable and skip linking since there's no parent
            if node.is_root():
                starting_stage = node
                continue
            # find this node's parent by its id
            parent = stages[node.parent_stage_id]
            # add the child to the parent, linking them both ways
            parent.add_child(node)
        return stages, starting_stage

    def get_future_stages(self):
        """ Recursion, returns every stage below this object.
            Stops at the base case - last evolution which has no children"""
        if self.is_leaf():
            return []
        future_stages = []
        for child in self.children:
            # adds child to future_stages
            future_stages.append(child)
            # runs the function again adding every stage below this child
            future_stages.extend(child.get_future_stages())
        return future_stages