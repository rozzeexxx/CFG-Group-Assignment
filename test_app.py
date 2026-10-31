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
            "pet_name": "Fluff",
            "child_id": 2,
            "current_stage_id":1,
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

        # Checks whether the mocked is_asleep() method was called exactly once during the test.
        mock_is_asleep.assert_called_once()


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



if __name__ == "__main__":
    unittest.main()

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

# Rejecting a chore 
    @patch("app.Parent.review_chore")
    def test_review_chore_rejection_success(self, mock_review):
        """Test rejecting a chore completion"""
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

# Testing for an invalid status 

    def test_review_chore_invalid_status(self):
        """Testing that submitting an invalid status e.g. not approved or rejected will return a 400 error"""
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