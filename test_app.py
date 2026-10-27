import unittest
from unittest.mock import patch
from app import app

#------------------------------------------   Tests related to the child routes and pet's mood.   ------------------------------------------------------

# Test if the child doesn't exist.
class TestGetSpecifiedChild(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client() # Creates a client that can send simulated HTTP requests to the Flask application.

    @patch("app.fetch_child_by_id")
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

    @patch("app.fetch_chores_for_child")
    @patch("app.fetch_child_by_id")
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

    @patch("app.fetch_child_by_id")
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

    @patch("app.get_chore_count")
    @patch("app.get_child_balance")
    @patch("app.fetch_child_by_id")
    def test_get_balance_and_chores_completed(self, mock_child, mock_balance, mock_chore_count):

        mock_child.return_value = {
            "child_id":1,
            "child_name": "Emily",
            "parent_id":3,
            "location":"London"
        }  

        mock_balance.return_value = "2.50"
        mock_chore_count.return_value = 2

        response = self.client.get('/child/1/summary')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {
            "child_id":1,
            "balance":"2.50",
            "completed_chores":2
        })

    @patch("app.fetch_child_by_id")
    def test_child_not_found(self, mock_child):
        mock_child.return_value = None
    
        response = self.client.get("/child/999/summary")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json(), {"message": "Child is not found."})

# Test if the pet mood route works correctly.
class TestPetStatusRoute(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client() 

    @patch("app.Pet.is_asleep", return_value=False) # It temporarily replaces the real is_asleep() method during the test, so it won't fail, if it is runs after 10pm or before 6am.
    @patch("app.get_pet_with_child_city")
    @patch("app.getting_coordinates")
    @patch("app.getting_weather")
    def test_get_pet_status(self, mock_weather, mock_coordinates, mock_pet, mock_is_asleep):
        mock_coordinates.return_value = (50, 25) # These are not the real coordinates for London.
        mock_weather.return_value = {"condition": "Clouds"}
        
        mock_pet.return_value = {
            "pet_id": 1,
            "child_id": 2,
            "location": "London" 
        }
        
        response = self.client.get("/pet/1/status")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(response.get_json(), {
            "location": "London",
            "mood": "Sleepy.",
            "pet_id": 1,
            "sleep_message": "The pet is awake."
        })


if __name__ == "__main__":
    unittest.main()