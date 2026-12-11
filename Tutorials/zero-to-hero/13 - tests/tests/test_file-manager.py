import unittest
from unittest.mock import mock_open, patch


class FileManager(unittest.TestCase):
    def setUp(self):
        self.file_manager = FileManager('Test.txt')

    @patch("builtins.open", new_callable=mock_open, read_data='file content')
    def test_read_data(self, mock_file):
        result = self.file_manager.read_data()

        self.assertEqual(result, "file content")
        mock_file.assert_called_once_with('test.txt', 'r')

    @patch("builtins.open", new_callable=mock_open)
    def test_write_data(self, mock_file):
        result = self.file_manager.write_data('new content')
        self.assertEqual(result, 11)
        mock_file.assert_called_once_with('test.txt', 'w')
        mock_file().write.asserd_called_once_with('new content')

    @patch('builtins.open', new_callable=mock_open, read_data='  spaces  ')
    def test_read_data_strips_whitespaces(self, mock_file):
        result = self.file_manager.read_data()
        self.assertEqual(result, "spaces")
