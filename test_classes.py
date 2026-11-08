""" tests for classes """
import unittest
from unittest.mock import patch
from classes import Pet, PetStage, Parent
# Some tests directly test the classes in test_app, below we've added the Pet and PetStage classes to show Tree and Recursion work
#-------------------------------------Tests for PetStage and Pet classes
STAGES = [
            {"stage_id": 1, "stage_name": "Kitten", "theme": None, "chores_required": 0, "parent_stage_id": None},
            {"stage_id": 2, "stage_name": "Astronaut Kitten", "theme": "Space Explorers", "chores_required": 10, "parent_stage_id": 1},
            {"stage_id": 3, "stage_name": "Princess Kitten", "theme": "Princesses", "chores_required": 10, "parent_stage_id": 1},
            {"stage_id": 4, "stage_name": "Brave Kitten", "theme": "Superheroes", "chores_required": 10, "parent_stage_id": 1},
            {"stage_id": 5, "stage_name": "Galaxy Cat", "theme": "Space Explorers", "chores_required": 25, "parent_stage_id": 2},
            {"stage_id": 6, "stage_name": "Queen Cat", "theme": "Princesses", "chores_required": 25, "parent_stage_id": 3},
            {"stage_id": 7, "stage_name": "Superhero Cat", "theme": "Superheroes", "chores_required": 25, "parent_stage_id": 4},
        ]
class TestPetStage(unittest.TestCase):

    @patch("classes.db_utils.select_all_evolutions")
    def test_build_tree(self, mock_stages):
        """ this tests that the build tree method turns the stages into a linked tree """
        mock_stages.return_value = STAGES
        stages, starting_stage = PetStage.build_tree()
        # checks that the starting_stage has the id of one
        self.assertEqual(starting_stage.id, 1)
        # checks that the starting stage has no parent as it's the root
        self.assertEqual(starting_stage.parent, None)
        # checks that the starting stage's (the root) children's ids are 2, 3, and 4
        self.assertEqual([stage.id for stage in starting_stage.children], [2, 3, 4])
        # checks that Princess Kitten has one child, Queen Cat
        self.assertEqual(stages[3].children, [stages[6]])
        # checks that Queen Cat has no children as it's the leaf, children would return an empty list
        self.assertEqual(stages[6].children, [])

    @patch("classes.db_utils.select_all_evolutions")
    def test_future_stages_princess_kitten (self, mock_stages):
        """ This tests that the recursion for get_future_stages correctly returns all branches available for the middle child """
        mock_stages.return_value = STAGES
        stages, starting_stage = PetStage.build_tree()

        # call method on princess kitten stage (middle)
        future_stages_princess_kitten = PetStage.get_future_stages(stages[3])
        # check that it returns queen cat stage within a list
        self.assertEqual(future_stages_princess_kitten, [stages[6]])

    @patch("classes.db_utils.select_all_evolutions")
    def test_future_stages_kitten (self, mock_stages):
        """ This tests that the recursion for get_future_stages correctly returns all branches available for the root """
        mock_stages.return_value = STAGES
        stages, starting_stage = PetStage.build_tree()

        # call method on kitten stage (root)
        future_stages_kitten = PetStage.get_future_stages(stages[1])
        # check that it returns the rest of the stages by branch since its the starter
        # Space explorers -> Princesses -> Superheroes
        self.assertEqual(future_stages_kitten, [stages[2], stages[5], stages[3], stages[6], stages[4], stages[7]])
 
    @patch("classes.db_utils.select_all_evolutions")
    def test_future_stages_queen_cat (self, mock_stages):
        """ This tests that the recursion for get_future_stages correctly returns empty list for a leaf """
        mock_stages.return_value = STAGES
        stages, starting_stage = PetStage.build_tree()

        # call method on Queen Cat (leaf)
        future_stages_queen_cat = PetStage.get_future_stages(stages[6])
        # check that it returns an empty list
        self.assertEqual(future_stages_queen_cat, [])

class TestPet(unittest.TestCase):

    @patch("classes.db_utils.update_stage")
    @patch("classes.db_utils.select_all_evolutions")
    def test_evolve_pet(self, mock_stages, mock_update):
        """ This tests that the kitten correctly evolves to the next stage with 10 chores """
        mock_stages.return_value = STAGES
        stages, starting_stage = PetStage.build_tree()

        mock_pet = Pet(1, "Fluffy", 1, 1)
        # evolve_pet called with stages, 10 chores, next_stage_id 3 is selected (princess kitten)
        new_pet = mock_pet.evolve_pet(stages, 10, 3)
        # checks that update stage was called once
        mock_update.assert_called_once_with(1, 3)

        # check that the new stage_id is 3
        self.assertEqual(new_pet.current_stage_id, 3)

    @patch("classes.db_utils.update_stage")
    @patch("classes.db_utils.select_all_evolutions")
    def test_evolve_pet_not_enough_chores(self, mock_stages, mock_update):
        """ This tests that the kitten does not evolve to the next stage with insufficient chores """
        mock_stages.return_value = STAGES
        stages, starting_stage = PetStage.build_tree()

        mock_pet = Pet(1, "Fluffy", 1, 1)
        # evolve_pet called with stages, 8 chores (10 is required), next_stage_id 3 is selected (princess kitten)
        # Adapted from Python Docs, self.assertRaisesRegex was needed here to show both exception and message for the method called.
        with self.assertRaisesRegex(ValueError, "You need to complete 2 more chores to evolve."):
                    new_pet = mock_pet.evolve_pet(stages, 8, 3)
        # checks that update_stage was not called
        mock_update.assert_not_called()

    @patch("classes.db_utils.update_stage")
    @patch("classes.db_utils.select_all_evolutions")
    def test_evolve_pet_skipping_stage(self, mock_stages, mock_update):
        """ This tests that the kitten doesn't evolve straight to Queen Cat """
        mock_stages.return_value = STAGES
        stages, starting_stage = PetStage.build_tree()

        mock_pet = Pet(1, "Fluffy", 1, 1)
        # evolve_pet called with stages, 100 chores, next_stage_id 6 is selected (Queen Cat)
        with self.assertRaisesRegex(ValueError, "That stage isn't available"):
                    new_pet = mock_pet.evolve_pet(stages, 100, 6)
        # checks that update_stage was not called
        mock_update.assert_not_called()

#------------------------------------- Parent class tests for reviewing chores

class TestParent(unittest.TestCase):
    @patch("classes.db_utils.approve_completion_and_pay")
    @patch("classes.db_utils.select_completion")
    def test_review_chore_not_found(self, mock_select_completion, mock_approve):
        """ This tests that the review_chore method raises an error if the chore is not found """
        mock_select_completion.return_value = None
        mock_parent = Parent(1, "Parent1")
        with self.assertRaisesRegex(ValueError, "Not found: Chore not complete"):
            mock_parent.review_chore(1, "approved")
        # checks that approve_completion_and_pay was not called
        mock_approve.assert_not_called()

    @patch("classes.db_utils.approve_completion_and_pay")
    @patch("classes.db_utils.select_completion")
    def test_review_chore_approved(self, mock_select_completion, mock_approve):
        """ This tests that the review_chore method approves a chore and calls the approve_completion_and_pay method """
        mock_select_completion.return_value = {"completion_id": 1, "status": "pending"}
        mock_approve.return_value = {"message": "This chore has been approved and your payment has been recorded successfully"}
        review = Parent.review_chore(1, "approved")
        mock_approve.assert_called_once_with(1)
        self.assertEqual(review, {"message": "This chore has been approved and your payment has been recorded successfully"})

    @patch("classes.db_utils.reject_completion")
    @patch("classes.db_utils.select_completion")
    def test_review_chore_rejected(self, mock_select_completion, mock_reject_completion):
        """ This tests that the review_chore method rejects a chore and calls the reject_completion method """
        mock_select_completion.return_value = {"completion_id": 2, "status": "pending"}
        mock_reject_completion.return_value = {"message": "Chore rejected"}
        review = Parent.review_chore(1, "rejected")
        mock_reject_completion.assert_called_once_with(1)
        self.assertEqual(review, {"message": "Chore rejected"})
     
if __name__ == "__main__":
    unittest.main()
