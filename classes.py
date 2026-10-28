""" classes live here with their methods, for the sql part of the queries they live in db_utils"""

from db_utils import get_connection
from datetime import datetime, time # Used in the Pet class.

""" User class (the parent class that the below inherit from) """
# __init__

"""Parent class"""
# create() creates parent -> calls db_utils.insert_parent()

# add_chore() checks child is the parent's, and check val > £0 -> calls db_utils.insert_chore()

# set_chore_inactive() -> calls db_utils.select_chore() then db_utils.update_inactive_chore()

# get_pending_completions() -> calls db_utils.select_pending_completions()

# review_chore() -> calls db_utils.select_completion() then either db_utils.approve_pay() or db_utils.reject_completion()


""" Child class """
class Child:
    def __init__(self, child_id, child_name, parent_id, location):
        self.child_id = child_id
        self.child_name = child_name
        self.parent_id = parent_id
        self.location = location

# Used in Post method for child creation.

# create() creates child -> calls db_utils.insert_child()

# get_chores() -> calls db_utils.select_all_chores()

# complete_chore() -> calls db_utils.select_chore() then db_utils.insert_completion()

# get_chore_count() -> calls db_utils.count_approved_chores()

# get_balance() -> calls db_utils.sum_transactions()

""" Pet class """

class Pet:
    def __init__(self, 
                pet_id=None, 
                pet_name=None, 
                pet_type=None,
                pet_level=1, 
                child_id=None
                ):
        
        self.pet_id = pet_id
        self.pet_name = pet_name
        self.pet_type = pet_type
        self.pet_level = pet_level
        self.child_id = child_id

        
    def is_asleep(self):
        # Get the current time.
        current_time = datetime.now().time()

        return current_time >= time(22, 0) or current_time < time(6, 0)

    
# create() -> child must choose between cat or dog then calls db_utils.insert_pet()

# evolve_pet() -> uses get_future_stages() and makes sure the next stage is selected, making sure it is unlocked from chore counter
                # calls db_utils.update_stage()   
# get_pet_status() -> checks current time (awake or asleep) and weather for location to determine what pet is doing during the day (statuses should be stored in a dictionary for access)
                # calls db_utils.select_pet() which returns the location too
                # weatherapi.com allows for a town name or postcode to be the parameter
                # requests.get("http://api.weatherapi.com/v1/current.json", params = {"key": apikey (will be in .env), "q":location}
""" Pet stages class """
# build_tree() -> builds the tree after calling db_utils.select_all_evolutions stores in dictionary

# get_future_stages() -> gets all the pet's evolution options from build_tree()
