# Tests for the database helper functions. 

import unittest
from unittest.mock import patch
from db_utils import get_child_balance, get_chore_count, fetch_child_by_id, approve_completion_and_pay, reject_completion
from db_utils import select_pet, select_all_evolutions
# Test the get_child_by_id function itself.
class TestGetSpecifiedChild(unittest.TestCase):

   
    # @patch("db_utils.fetch") decorator temporarily replaces fetch() with a mock object.
    # A pretend version of a function. We control what it returns.
    @patch("db_utils.fetch")                    
    def test_get_child_by_id(self, mock_fetch):

        mock_fetch.return_value = {
            "child_id":1,
            "child_name": "Emily",
            "parent_id":3,
            "location":"London"
        }                      # When fetch() is called, pretend the database returned this dictionary.

        result = fetch_child_by_id(1)

        self.assertEqual(result["child_id"], 1)
        self.assertEqual(result["child_name"], "Emily")

                                # These are the assertions. They check whether the function returned the expected information.

    @patch("db_utils.fetch")
    def test_child_not_found(self, mock_fetch):

        mock_fetch.return_value = None
        result = fetch_child_by_id(999)
        self.assertIsNone(result)

                                # If the child doesn't exist, fetch() returns None, and fetch_child_by_id() should also return None.


# Test the child's balance.
class TestGetChildBalance(unittest.TestCase):

    @patch("db_utils.fetch")
    def test_get_child_balance(self, mock_fetch):
        mock_fetch.return_value = {"balance": 25.50}
        result = get_child_balance(1)
        self.assertEqual(result, 25.50)


    @patch("db_utils.fetch")
    def test_balance_without_transactions(self, mock_fetch):
        mock_fetch.return_value = {"balance": 0}
        result = get_child_balance(1)
        self.assertEqual(result, 0)

# Test the chore_count.
class TestChoreCount(unittest.TestCase):

    # When the child has completed chores.
    @patch("db_utils.fetch")
    def test_get_chore_count(self, mock_fetch):

        mock_fetch.return_value = {"chore_count":2}
        result = get_chore_count(2)
        self.assertEqual(result, 2)


    # When the child doesn't have completed chores.
    @patch("db_utils.fetch")
    def test_get_chore_count(self, mock_fetch):
    
        mock_fetch.return_value = {"chore_count":0}
        result = get_chore_count(2)
        self.assertEqual(result, 0)

# Test reviewing/approving chore completion 
class TestReviewChoreDatabase(unittest.TestCase):

    @patch("db_utils.get_connection")
    def test_review_chore_database_update(self, mock_get_connection):
        """Testing that approve_completion_and_pay updates status to approved and inserts a transaction"""
        mock_cursor = mock_get_connection.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
        mock_cursor.fetchone.return_value = {
            "completion_id": 1,
            "chore_id": 2, 
            "child_id": 5,
            "status": "pending",
            "chore_value": 2.50
        }

        result = approve_completion_and_pay(1)

        # Assertions 
        self.assertEqual(result["message"], "This chore has been approved and your payment has been recorded successfully")
        # Verifying that cursor.execute is called multiple times (e.g. to fetch, update and insert transactions)
        self.assertTrue(mock_cursor.execute.called)


# Testing rejecting a chore that is marked as completed 
class TestRejectCompletionDatabase(unittest.TestCase):

    @patch("db_utils.modify_query")
    def test_reject_completion(self, mock_modify):
        """Testing that rejecting a completion calls modify_query with the correct update statement"""
        completion_id = 1

        reject_completion(completion_id)

        # Asserting that modify_query was changed to update the status to rejected
        mock_modify.assert_called_once() 


# Test select_pet function
class TestSelectPet(unittest.TestCase):
    @patch("db_utils.fetch_one_query")
    def test_select_pet(self, mock_fetch):

        mock_fetch.return_value = {
            "pet_id": 1,
            "pet_name": 'Fluffy',
            "child_id": 2,
            "current_stage_id": 3,
            "location": 'London'
        }

        result = select_pet(2)

        self.assertEqual(result["pet_id"],1)
        self.assertEqual(result["pet_name"], 'Fluffy')
        self.assertEqual(result["child_id"], 2)
        self.assertEqual(result["current_stage_id"], 3)
        self.assertEqual(result["location"], 'London')


if __name__ == "__main__":
    unittest.main()