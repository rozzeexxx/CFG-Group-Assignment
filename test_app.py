import unittest
import requests
from unittest.mock import patch, Mock
from app import app
from classes import Parent,Child, Pet, PetStage
from weather_utils import getting_coordinates, getting_weather
import mysql.connector

# mocking building the tree here because otherwise the tests rely on a DB connection
STAGES = [
            {"stage_id": 1, "stage_name": "Kitten", "theme": None, "chores_required": 0, "parent_stage_id": None},
            {"stage_id": 2, "stage_name": "Astronaut Kitten", "theme": "Space Explorers", "chores_required": 10, "parent_stage_id": 1},
            {"stage_id": 3, "stage_name": "Princess Kitten", "theme": "Princesses", "chores_required": 10, "parent_stage_id": 1},
            {"stage_id": 4, "stage_name": "Brave Kitten", "theme": "Superheroes", "chores_required": 10, "parent_stage_id": 1},
            {"stage_id": 5, "stage_name": "Galaxy Cat", "theme": "Space Explorers", "chores_required": 25, "parent_stage_id": 2},
            {"stage_id": 6, "stage_name": "Queen Cat", "theme": "Princesses", "chores_required": 25, "parent_stage_id": 3},
            {"stage_id": 7, "stage_name": "Superhero Cat", "theme": "Superheroes", "chores_required": 25, "parent_stage_id": 4},
        ]

# using patch as a context manager to build the tree at the start
with patch("classes.db_utils.select_all_evolutions", return_value = STAGES):
    MOCK_STAGES, MOCK_STARTING_STAGE = PetStage.build_tree()
#------------------------------------------   Tests related to the child routes and pet's mood.   ------------------------------------------------------
# Test the methods in the Child class.
class TestChildClass(unittest.TestCase):

    # Test get_child_by_id()
    @patch("classes.db_utils.fetch_child_by_id")
    def test_get_child_by_id(self, mock_fetch):

        mock_fetch.return_value = {
            "child_id": 1,
            "child_name": "Emily",
            "parent_id": 3,
            "location": "London"
        }

        child = Child.get_child_by_id(1)

        self.assertIsInstance(child, Child)
        self.assertEqual(child.child_name, "Emily")

    # Test child doesn't exist
    @patch("classes.db_utils.fetch_child_by_id")
    def test_child_not_found(self, mock_fetch):

        mock_fetch.return_value = None

        child = Child.get_child_by_id(999)

        self.assertIsNone(child)

    # Checks if it creates a Child object using the information provided
    # and correctly interacts with the database function.
    @patch("classes.db_utils.insert_child")
    def test_create_child(self, mock_insert):

        #Pretend that the database successfully created the child and returned ID 5.
        mock_insert.return_value = 5

        # Create the child.
        child = Child.create("Lisa", 1, "Paris")

        # Check that a Child object was returned.
        self.assertIsInstance(child, Child)

        # Check the child's attributes.
        self.assertEqual(child.child_id, 5)
        self.assertEqual(child.child_name, "Lisa")
        self.assertEqual(child.parent_id, 1)
        self.assertEqual(child.location, "Paris")

        # Check that insert_child() was called correctly.
        mock_insert.assert_called_once_with(
            "Lisa", 1, "Paris"
        )
# Test the POST route for creating a parent
class TestCreateParent(unittest.TestCase):
    
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()
        
        #Test creating a parent successfully
    @patch("app.Parent.create")
    def test_create_parent(self,mock_create):
            
        mock_create.return_value = Parent(
            5, 
            "Alice"
        )
       
        response = self.client.post(
           "/parents",
           json={"parent_name": "Alice"}
        )
        self.assertEqual(response.status_code, 201)
        
        self.assertEqual(response.get_json(),{
            "message": "Parent created successfully.",
            "parent_id": 5,
            "parent_name": "Alice"
        })
        
        # Check that Parent.create() was called correctly.
        mock_create.assert_called_once_with("Alice")
        
    #What if the parent name is missing?
    @patch("app.Parent.create")
    def test_create_parent_missing_data(self, mock_create):
        
        response = self.client.post("/parents",json = {})
        
        self.assertEqual(response.get_json(), {
            "message": "Missing parent information."
        })
        
        # Parent.Create() should not be called.
        mock_create.assert_not_called()

# Test the POST route for creating a child.
class TestCreateChild(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

        # print(app.url_map) - gives you back all the routes in the Flask app - pretty cool.

    @patch("app.Child.create")
    def test_create_child(self, mock_create):

        mock_create.return_value = Child(
            5,
            "Lisa",
            1,
            "Paris"
        )

        response = self.client.post("/child",
                                    json = {"child_name":"Lisa", 
                                            "parent_id":1,
                                            "location":"Paris"})

        self.assertEqual(response.status_code, 201)

        self.assertEqual(response.get_json(),{
            "message": "Child created successfully.",
            "child_id": 5,
            "child_name":"Lisa",
            "parent_id":1,
            "location": "Paris"
        })

        # Check that Child.create() was called correctly.
        mock_create.assert_called_once_with(
            "Lisa", 1, "Paris"
        )

    # What if one of the fields is missing?
    @patch("app.Child.create")
    def test_create_child_missing_data(self, mock_create):
            
        response = self.client.post("/child", json = {"child_name":"Lisa", 
                                                      "parent_id":1
                                                      })
    
        self.assertEqual(response.status_code, 400)
    
        self.assertEqual(response.get_json(),{
            "message": "Missing child information."})
    
        # Child.create() should not be called.
        mock_create.assert_not_called()


# Test if the child doesn't exist.
class TestGetSpecifiedChild(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client() # Creates a client that can send simulated HTTP requests to the Flask application.

    @patch("classes.db_utils.fetch_child_by_id")
    def test_child_not_found(self, mock_child):
        mock_child.return_value = None

        response = self.client.get("/child/999")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json(), {"message": "Child is not found."})


# Test if the child exists and the get all chores route works correctly.
class TestGetAllChores(unittest.TestCase):

    def setUp(self):
            app.config["TESTING"] = True
            self.client = app.test_client()

    @patch("app.Child.get_chores")
    @patch("classes.db_utils.fetch_child_by_id")
    def test_get_all_chores_for_child(self, mock_child, mock_chores):
        
        mock_child.return_value = {
            "child_id":1,
            "child_name": "Emily",
            "parent_id":3,
            "location":"London"
        }

        mock_chores.return_value = ["Clean bedroom","Wash dishes"]
       
        response = self.client.get("/child/1/chores")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(response.get_json(), ["Clean bedroom", "Wash dishes"])

    @patch("classes.db_utils.fetch_child_by_id")
    def test_child_not_found(self, mock_child):
    
        mock_child.return_value = None
    
        response = self.client.get("/child/999/chores")
    
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json(), {"message": "Child is not found."})

# Test if the balance route works correctly.
class TestBalance(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    @patch("app.Child.get_chore_count")
    @patch("app.Child.get_balance")
    @patch("classes.db_utils.fetch_child_by_id")
    def test_get_balance_and_chores_completed(self, mock_child, mock_balance, mock_chore_count):

        mock_child.return_value = {
            "child_id":1,
            "child_name": "Emily",
            "parent_id":3,
            "location":"London"
        }  

        mock_balance.return_value = 2.50
        mock_chore_count.return_value = 2

        response = self.client.get('/child/1/summary')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {
            "child_id":1,
            "balance":2.50,
            "completed_chores":2
        })

    @patch("classes.db_utils.fetch_child_by_id")
    def test_child_not_found(self, mock_child):
        mock_child.return_value = None
    
        response = self.client.get("/child/999/summary")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json(), {"message": "Child is not found."})


# Test if the pet status route works correctly.
class TestPetStatusRoute(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client() 

    @patch("app.Pet.is_asleep", return_value=False) # It temporarily replaces the real is_asleep() method during the test, so it won't fail, if it is runs after 10pm or before 6am.
    @patch("app.Pet.get_pet_by_child_id")
    @patch("app.Child.get_child_by_id")
    @patch("app.getting_coordinates")
    @patch("app.getting_weather")
    def test_get_pet_status(self, mock_weather, mock_coordinates, mock_child, mock_pet, mock_is_asleep):
        # Mock the coordinates.
        mock_coordinates.return_value = (50, 25) # These are not the real coordinates for London.
        
        # Mock the weather.
        mock_weather.return_value = {"condition": "Clouds"}

        # Mock the child's data.
        mock_child.return_value = Child(
            child_id=2,
            child_name="James",
            parent_id=1,
            location="Reading"

        )

        # Mock the pet's data.
        mock_pet.return_value = Pet(
            pet_id=1,
            pet_name= "Fluff",
            child_id=2,
            current_stage_id=1
        )
        
        response = self.client.get("/child/2/pet/status")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(response.get_json(), {
            "child_id": 2,
            "pet_id": 1,
            "location": "Reading",
            "mood": "Sleepy.",
            "sleep_message": "The pet is awake."
        })

        # Checks whether the mocked is_asleep() method was called exactly once during the test.
        mock_is_asleep.assert_called_once()

    # If child is not found.
    @patch("app.Child.get_child_by_id", return_value=None)
    def test_child_not_found(self, mock_child):

        response = self.client.get("/child/99/pet/status")

        self.assertEqual(response.status_code, 404)

        self.assertEqual(response.get_json(), {
            "message": "Child is not found."
        })

    # If pet is not found.
    @patch("app.Pet.get_pet_by_child_id", return_value=None)
    @patch("app.Child.get_child_by_id")
    def test_pet_not_found(self, mock_child, mock_pet):

        mock_child.return_value = Child(
            child_id=2,
            child_name="James",
            parent_id=1,
            location="Reading"
        )

        response = self.client.get("/child/2/pet/status")

        self.assertEqual(response.status_code, 404)

        self.assertEqual(response.get_json(), {
            "message": "Pet is not found."
        })


# Test whether the coordinates can be retrieved successfully.
class TestWeatherAPI(unittest.TestCase):

    # Test whether coordinates can be retrieved succesfully.
    @patch("weather_utils.requests.get")
    def test_getting_coordinates(self, mock_get):

        # Creates a mock object to simulate an API response.
        mock_response = Mock()

        mock_response.json.return_value = [
            {
                "lat": 51,
                "lon": 0
            }
        ]

        # Simulates a successful HTTP response.
        mock_response.raise_for_status.return_value = None

        # Connects the mock request to the fake response.
        mock_get.return_value = mock_response

        coordinates = getting_coordinates("London")

        self.assertIsInstance(coordinates, tuple)

        latitude, longitude = coordinates

        self.assertIsNotNone(latitude)
        self.assertIsNotNone(longitude)

        self.assertIsInstance(latitude, (int, float))
        self.assertIsInstance(longitude, (int, float))


    # Test if weather information can be retrieved successfully.
    @patch("weather_utils.requests.get")
    def test_getting_weather(self, mock_get):

        mock_response = Mock()
        mock_response.json.return_value = {
            "weather": [
                {"main" : "Clouds"}
            ]
        }

        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        weather = getting_weather(51, 0)

        self.assertIn("condition", weather)

        self.assertIsInstance(weather["condition"], str)

        # Ensures that the condition is not an empty string.
        self.assertTrue(weather["condition"])

        self.assertEqual(weather["condition"], "Clouds")

    # Tests when the location is not found.
    @patch("weather_utils.requests.get")
    def test_location_not_found(self, mock_get):

        mock_response = Mock()

        mock_response.json.return_value = []

        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        coordinates = getting_coordinates("UnknownCity")

        self.assertIn("error", coordinates)

        self.assertEqual(
            coordinates["error"],
            "Location is not found."
        )

    # Tests when the location is without latitude or longitude.
    @patch("weather_utils.requests.get")
    def test_coordinates_not_found(self, mock_get):

        mock_response = Mock()

        # Simulates missing coordinates.
        mock_response.json.return_value = [
            {
                "lat": None,
                "lon": None
            }
        ]

        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        coordinates = getting_coordinates("London")

        self.assertIn("error", coordinates)

        self.assertEqual(
            coordinates["error"],
            "Coordinates are not found."
        )

    # Tests for missing weather information.
    @patch("weather_utils.requests.get")
    def test_weather_information_missing(self, mock_get):

        # Creates a mock response.
        mock_response = Mock()

        # Simulates an empty API response.
        mock_response.json.return_value = {}

        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        weather = getting_weather(51, 0)

        self.assertIn("error", weather)

        self.assertEqual(
            weather["error"],
            "Unable to retrieve weather data."
        )

# Tests for deleting a chore that has not been completed

class TestDeleteChore(unittest.TestCase):

    def setUp(self):
        # Test the Flask application using a test client
        app.config["TESTING"] = True
        self.client = app.test_client()

    @patch("app.db_utils.modify_query")
    @patch("app.db_utils.fetch_one_query")
    def test_delete_chore_success(self, mock_fetch, mock_modify):
        # Test that the chore exists and has no completion history
        mock_fetch.side_effect = [
            {"chore_id": 1},
            None
        ]

        # Test deleting the chore
        response = self.client.delete("/chores/1")

        # Test that the route returns a successful response
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {"message": "Chore deleted successfully"}
        )

        # Test that the database delete function was called
        mock_modify.assert_called_once_with(
            "DELETE FROM Chore WHERE chore_id = %s",
            (1,)
        )

    @patch("app.db_utils.fetch_one_query")
    def test_delete_chore_not_found(self, mock_fetch):
        # Test that the route handles a chore that does not exist
        mock_fetch.return_value = None

        # Test deleting a nonexistent chore
        response = self.client.delete("/chores/999")

        # Test that the route returns a 404 error
        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.get_json(),
            {"error": "Chore not found"}
        )

    @patch("app.db_utils.modify_query")
    @patch("app.db_utils.fetch_one_query")
    def test_delete_chore_with_completion_history(
        self, mock_fetch, mock_modify
    ):
        # Test that the chore exists and has completion history
        mock_fetch.side_effect = [
            {"chore_id": 1},
            {"completion_id": 1}
        ]

        # Test attempting to delete a chore with completion history
        response = self.client.delete("/chores/1")

        # Test that the route prevents deletion
        self.assertEqual(response.status_code, 409)
        self.assertEqual(
            response.get_json(),
            {"error": "Cannot delete a chore with completion history"}
        )

        # Test that the database delete function was not called
        mock_modify.assert_not_called()

# Pet related tests------------------------------------------------------
# Test for getting all the future stages of child's pet
class TestFutureStages(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    @patch("app.stages", MOCK_STAGES)
    @patch("app.PetStage.get_future_stages")
    @patch("app.Pet.get_pet_by_child_id")
    def test_future_stages_for_this_pet(self, mock_load, mock_future):
        # mocked selected pet returned as an object (on starter stage)
        mock_load.return_value = Pet(1, "Fluffy", 1, 1)
        # mocked future stages to be princess cat and queen cat as a list
        mock_future.return_value = [MOCK_STAGES[3], MOCK_STAGES[6]]

        # testing getting the response and data for calling the future endpoint for child 1
        response = self.client.get("/pet/1/future")
        data = response.get_json()
        # tests that the Pet.get_pet_by_child_id mock method was called from the endpoint with the parameter 1
        mock_load.assert_called_once_with(1)
        # checking response is a success
        self.assertEqual(response.status_code, 200)
        # checking that the returned data is the future stages on the princesses theme
        self.assertEqual(data, [
            {"stage_id": 3, "stage_name": 'Princess Kitten', "theme": 'Princesses',"chores_required": 10, "parent_stage_id": 1},
            {"stage_id": 6, "stage_name": 'Queen Cat', "theme": 'Princesses',"chores_required": 25, "parent_stage_id": 3}
        ])

    @patch("app.Pet.get_pet_by_child_id")
    def test_no_pet(self, mock_load):
        # mock that there is no pet returned
        mock_load.return_value = None

        response = self.client.get("/pet/1/future")
        data = response.get_json()
        mock_load.assert_called_once_with(1)

        self.assertEqual(response.status_code, 404)
        self.assertEqual(data, {"error": "You do not have a pet"})

    @patch("app.stages", MOCK_STAGES)
    @patch("app.PetStage.get_future_stages")
    @patch("app.Pet.get_pet_by_child_id")
    def test_no_more_evolutions(self, mock_load, mock_future):
        # mocked selected pet returned as object on the last stage
        mock_load.return_value = Pet(1, "Fluffy", 1, 6)
        # mocked future stages to be none as its the last evolution
        mock_future.return_value = []

        # testing getting the response and data for calling the future endpoint for child 1
        response = self.client.get("/pet/1/future")
        data = response.get_json()
        # tests that the Pet.get_pet_by_child_id mock method was called from the endpoint with the parameter 1
        mock_load.assert_called_once_with(1)
        # checking response failed
        self.assertEqual(response.status_code, 404)
        # checking that the returned data gives an error since it's the last stage
        self.assertEqual(data, {"error": 'There are no more evolutions for this pet'})

# Test for evolving the pet
class TestEvolvePet(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    @patch("app.stages", MOCK_STAGES)
    @patch("app.db_utils.get_chore_count")
    @patch("app.Pet.get_pet_by_child_id")
    @patch("app.Pet.evolve_pet")
    def test_evolving_pet(self, mock_evolve, mock_load, mock_chore_count):
        # mock selected pet with enough chores to evolve to the next stage Princess Kitten
        mock_load.return_value = Pet(1, "Fluffy", 1, 1)
        mock_chore_count.return_value = 10
        mock_evolve.return_value = Pet(1, "Fluffy", 1, 3)

        # testing getting the response and data for calling the evolve endpoint for child 1 with the next_stage_id for post method
        response = self.client.post("/pet/1/evolve", json={"next_stage_id": 3})
        data = response.get_json()
        # checks that the pet was loaded with child_id 1
        mock_load.assert_called_once_with(1)
        # checks that evolve_pet was called with the current pet object, the stages, chore count, and next_stage_id
        mock_evolve.assert_called_once_with(mock_load.return_value, MOCK_STAGES, 10, 3)

        # checking it's a success
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data, {"message": 'Your pet has evolved to the next stage!', "stage_name": 'Princess Kitten'})

    @patch("app.stages", MOCK_STAGES)
    @patch("app.db_utils.get_chore_count")
    @patch("app.Pet.get_pet_by_child_id")
    @patch("app.Pet.evolve_pet")
    def test_not_enough_chores(self, mock_evolve, mock_load, mock_chore_count):
        mock_load.return_value = Pet(1, "Fluffy", 1, 1)
        mock_chore_count.return_value = 1
        mock_evolve.side_effect = ValueError("You need to complete 9 more chores to evolve.")

        # testing getting the response and data for calling the evolve endpoint for child 1 with the next_stage_id for post method
        response = self.client.post("/pet/1/evolve", json={"next_stage_id": 3})
        data = response.get_json()
        # checks that the pet was loaded with child_id 1
        mock_load.assert_called_once_with(1)
        # checks that evolve_pet was called with the current pet object, the stages, chore count, and next_stage_id
        mock_evolve.assert_called_once_with(mock_load.return_value, MOCK_STAGES, 1, 3)

        # checking it failed
        self.assertEqual(response.status_code, 400)
        self.assertEqual(data, {"error": "You need to complete 9 more chores to evolve."})

    @patch("app.db_utils.get_chore_count")
    @patch("app.Pet.get_pet_by_child_id")
    @patch("app.Pet.evolve_pet")
    def test_no_stage_selected(self, mock_evolve, mock_load, mock_chore_count):
        mock_load.return_value = Pet(1, "Fluffy", 1, 1)
        mock_chore_count.return_value = 10

        # testing getting the response and data for calling the evolve endpoint for child 1 with no next_stage_id
        response = self.client.post("/pet/1/evolve", json={})
        data = response.get_json()
        # checks that the pet was loaded with child_id 1
        mock_load.assert_called_once_with(1)
        # checks that evolve_pet was not called since the user didn't input a next_stage_id
        mock_evolve.assert_not_called()

        # checking it failed
        self.assertEqual(response.status_code, 400)
        self.assertEqual(data, {"error": "You need to select a stage"})

    @patch("app.stages", MOCK_STAGES)
    @patch("app.db_utils.get_chore_count")
    @patch("app.Pet.get_pet_by_child_id")
    @patch("app.Pet.evolve_pet")
    def test_invalid_stage(self, mock_evolve, mock_load, mock_chore_count):
        mock_load.return_value = Pet(1, "Fluffy", 1, 1)
        mock_chore_count.return_value = 10
        mock_evolve.side_effect = ValueError("This stage does not exist")

        # testing getting the response and data for calling the evolve endpoint for child 1 with the next_stage_id that does not exist
        response = self.client.post("/pet/1/evolve", json={"next_stage_id": 999})
        data = response.get_json()
        # checks that the pet was loaded with child_id 1
        mock_load.assert_called_once_with(1)
        # checks that evolve_pet was called with the current pet object, the stages, chore count, and next_stage_id
        mock_evolve.assert_called_once_with(mock_load.return_value, MOCK_STAGES, 10, 999)

        # checking it failed
        self.assertEqual(response.status_code, 400)
        self.assertEqual(data, {"error": "This stage does not exist"})

    @patch("app.stages", MOCK_STAGES)
    @patch("app.db_utils.get_chore_count")
    @patch("app.Pet.get_pet_by_child_id")
    @patch("app.Pet.evolve_pet")
    def test_skipping_stages(self, mock_evolve, mock_load, mock_chore_count):
        mock_load.return_value = Pet(1, "Fluffy", 1, 1)
        mock_chore_count.return_value = 100
        mock_evolve.side_effect = ValueError("That stage isn't available")

        # testing getting the response and data for calling the evolve endpoint for child 1 with the next_stage_id that isn't its child stage
        response = self.client.post("/pet/1/evolve", json={"next_stage_id": 6})
        data = response.get_json()
        # checks that the pet was loaded with child_id 1
        mock_load.assert_called_once_with(1)
        # checks that evolve_pet was called with the current pet object, the stages, chore count, and next_stage_id
        mock_evolve.assert_called_once_with(mock_load.return_value, MOCK_STAGES, 100, 6)

        # checking it failed
        self.assertEqual(response.status_code, 400)
        self.assertEqual(data, {"error": "That stage isn't available"})

    @patch("app.Pet.evolve_pet")
    @patch("app.Pet.get_pet_by_child_id")
    def test_no_pet(self, mock_load, mock_evolve):
        # mock that there is no pet returned
        mock_load.return_value = None

        response = self.client.post("/pet/1/evolve", json={"next_stage_id": 3})
        data = response.get_json()
        mock_load.assert_called_once_with(1)
        # tests that evolve_pet was not called since the child has no pet
        mock_evolve.assert_not_called()

        self.assertEqual(response.status_code, 404)
        self.assertEqual(data, {"error": "You do not have a pet"})

class TestCreatePet(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    @patch("app.starting_stage", MOCK_STARTING_STAGE)
    @patch("app.Pet.create")
    def test_pet_create(self, mock_create):
        # mock that this method creates the child's pet as an object
        mock_create.return_value = Pet(1, "Fluffy", 1, 1)
        # testing the response and data when calling the create endpoint with user input Fluffy as the name
        response = self.client.post("/pet/1/create", json={"pet_name": 'Fluffy'})
        data = response.get_json()
        # making sure it is called only once with the name, child_id, and starting_stage_id (which is 1 for the kitten)
        mock_create.assert_called_once_with("Fluffy", 1, 1)
        # checking the creation was a success
        self.assertEqual(response.status_code, 201)
        self.assertEqual(data, {"message": 'Your kitten Fluffy has been born!', "pet_id": 1})

    @patch("app.starting_stage", MOCK_STARTING_STAGE)
    @patch("app.Pet.create")
    def test_already_have_a_pet(self, mock_create):
        # mock that this method does not create a pet object
        mock_create.side_effect = mysql.connector.IntegrityError("You already have a pet")
        # testing the response and data when calling the create endpoint with user input Fluffy as the name
        response = self.client.post("/pet/1/create", json={"pet_name": 'Fluffy'})
        data = response.get_json()
        # making sure it is called only once with the name, child_id, and starting_stage_id (which is 1 for the kitten)
        mock_create.assert_called_once_with("Fluffy", 1, 1)
        # checking the creation was a failure
        self.assertEqual(response.status_code, 409)
        self.assertEqual(data, {"error": 'You already have a pet'})   

    @patch("app.starting_stage", MOCK_STARTING_STAGE)
    @patch("app.Pet.create")
    def test_invalid_name(self, mock_create):
        # mock that this method does not create a pet object
        mock_create.side_effect = ValueError("Invalid name")
        # testing the response and data when calling the create endpoint with no user input
        response = self.client.post("/pet/1/create", json={})
        data = response.get_json()
        # making sure it is called only once with no name, child_id, and starting_stage_id (which is 1 for the kitten)
        mock_create.assert_called_once_with(None, 1, 1)
        # checking the creation was a failure
        self.assertEqual(response.status_code, 400)
        self.assertEqual(data, {"error": 'Invalid name'}) 

# Tests for reviewing chore completion (either approving or rejecting) - Daisy 
# Approving a chore
class TestReviewChoreRoute(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    @patch("app.Parent.review_chore")
    def test_review_chore_success(self, mock_review):
        """Test successfully approving a chore completion"""
        response = self.client.post(
            "/completions/1/review",
            json={"status": "approved"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {"message": "Chore 1 is approved"}
        )
        mock_review.assert_called_once_with(1, "approved")

# Testing for an invalid status 
    @patch("app.db_utils.select_completion")
    def test_review_chore_invalid_status(self, mock_completion):
        """Testing that submitting an invalid status e.g. not approved or rejected will return a 400 error"""
        mock_completion.return_value = {"completion_id": 1, "status": "pending"}
        response = self.client.post(
            "/completions/1/review",
            json={"status": "super_approved"}
      )

    # Expecting a bad request status code for inputting invalid info
        self.assertEqual(response.status_code, 400) 

# Testing rejecting a chore 
   
    @patch("app.Parent.review_chore")
    def test_review_chore_rejection_success(self, mock_review):
        """Testing rejecting a chore that has been completed"""
        response = self.client.post(
            "/completions/1/review",
            json={"status": "rejected"}
    )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {"message": "Chore 1 is rejected"}
    )
        mock_review.assert_called_once_with(1, "rejected")


# Tests for the parent adding a new chore for their child.

class TestAddChore(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    @patch("app.db_utils.insert_chore")
    @patch("app.db_utils.fetch_child_by_id")
    def test_add_chore_success(self, mock_child, mock_insert):
        mock_child.return_value = {"child_id": 1, "child_name": "Emily", "parent_id": 3, "location": "London"}
        mock_insert.return_value = 7

        response = self.client.post(
            "/chores", json={"parent_id": 3, "chore_name": "Wash dishes", "chore_value": 2.50, "assigned_child_id": 1}
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json(), {"message": "Chore created successfully", "chore_id": 7})

    @patch("app.db_utils.fetch_child_by_id")
    def test_add_chore_wrong_parent(self, mock_child):
        mock_child.return_value = {"child_id": 1, "child_name": "Emily", "parent_id": 3, "location": "London"}

        response = self.client.post(
            "/chores", json={"parent_id": 99, "chore_name": "Wash dishes", "chore_value": 2.50, "assigned_child_id": 1}
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "This child does not belong to this parent"})

    def test_add_chore_invalid_value(self):
        response = self.client.post(
            "/chores", json={"parent_id": 3, "chore_name": "Wash dishes", "chore_value": 0, "assigned_child_id": 1}
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "Chore value must be greater than £0"})


# Tests for a child marking a chore as complete.

class TestCompleteChore(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    @patch("app.db_utils.insert_completion")
    @patch("app.db_utils.select_chore")
    @patch("app.fetch_child_by_id")
    def test_complete_chore_success(self, mock_child, mock_chore, mock_insert):
        mock_child.return_value = {"child_id": 1, "child_name": "Emily", "parent_id": 3, "location": "London"}
        mock_chore.return_value = {"chore_id": 1, "assigned_child_id": 1, "is_active": True}
        mock_insert.return_value = 4

        response = self.client.post("/chores/1/complete", json={"child_id": 1})

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.get_json(), {"message": "Chore marked as complete, awaiting approval", "completion_id": 4}
        )

    @patch("app.fetch_child_by_id")
    def test_complete_chore_child_not_found(self, mock_child):
        mock_child.return_value = None

        response = self.client.post("/chores/1/complete", json={"child_id": 999})

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json(), {"message": "Child is not found."})

    @patch("app.db_utils.select_chore")
    @patch("app.fetch_child_by_id")
    def test_complete_chore_not_assigned(self, mock_child, mock_chore):
        mock_child.return_value = {"child_id": 1, "child_name": "Emily", "parent_id": 3, "location": "London"}
        mock_chore.return_value = {"chore_id": 1, "assigned_child_id": 2, "is_active": True}

        response = self.client.post("/chores/1/complete", json={"child_id": 1})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "This chore is not assigned to this child"})

# Test viewing pending chores
class TestPendingChores(unittest.TestCase):
    
    def setUp(self):
        self.client = app.test_client()
        
    @patch("app.Parent.view_pending_chores_for_approval")
    def test_pending_chores(self, mock_pending):
        mock_pending.return_value = [{"chore_id": 1}]
        
        response = self.client.get("/parents/1/children/2/pending")
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), [{"chore_id": 1}])
        
    @patch("app.Parent.view_pending_chores_for_approval")
    def test_pending_chores_not_found(self, mock_pending):
        mock_pending.side_effect = ValueError("Not found")
        
        response = self.client.get("/parents/1/children/2/pending")
        
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json(),{"error": "Not found"})
        



if __name__ == "__main__":
    unittest.main()