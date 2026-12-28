import unittest
from unittest.mock import Mock, patch

from sicm_analyzer.data_manager import UndoRedoData
from sicm_analyzer.main import Controller


class RenameViewTests(unittest.TestCase):
    def setUp(self):
        with patch("sicm_analyzer.main.GraphCanvas"):
            self.controller = Controller(Mock())
        self.controller.current_selection = "before.sicm"
        self.controller.data_manager.add_data_object("before.sicm", ([UndoRedoData(None)], []))
        self.controller.view_manager.create_view("before.sicm")
        self.view = self.controller.view_manager.get_view("before.sicm")
        self.view.toggle_axes()

    def test_renamed_item_can_be_selected_again(self):
        with patch("sicm_analyzer.main.QInputDialog.getText", return_value=("after.sicm", True)):
            self.controller.rename_selection()

        item = Mock()
        item.text.return_value = "after.sicm"
        with patch.object(self.controller, "update_figures_and_status"):
            self.controller.item_selection_changed_event(item)

        self.assertIsNone(self.controller.view_manager.get_view("before.sicm"))
        self.assertIs(self.controller.view_manager.get_view("after.sicm"), self.view)
        self.controller.main_window.action_toggle_axes.setChecked.assert_called_once_with(False)

    def test_existing_name_leaves_both_views_unchanged(self):
        self.controller.data_manager.add_data_object("taken.sicm", ([], []))
        self.controller.view_manager.create_view("taken.sicm")
        other = self.controller.view_manager.get_view("taken.sicm")
        with patch("sicm_analyzer.main.QInputDialog.getText", return_value=("taken.sicm", True)):
            self.controller.rename_selection()

        self.assertEqual(self.controller.current_selection, "before.sicm")
        self.assertIs(self.controller.view_manager.get_view("before.sicm"), self.view)
        self.assertIs(self.controller.view_manager.get_view("taken.sicm"), other)
        self.controller.main_window.change_item_name.assert_not_called()
