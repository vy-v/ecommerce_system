import unittest
from domain.value_objects.category import Category


class TestCategory(unittest.TestCase):

    def test_valid_category(self):
        category = Category(name="Electronics")
        self.assertEqual(category.name, "Electronics")

    def test_category_name_stripped_and_title_cased(self):
        category = Category(name="  home & garden  ")
        self.assertEqual(category.name, "Home & Garden")

    def test_category_name_title_cased(self):
        category = Category(name="Video Games")
        self.assertEqual(category.name, "Video Games")

    def test_category_name_uppercase(self):
        category = Category(name="BOOKS")
        self.assertEqual(category.name, "Books")

    def test_empty_name(self):
        with self.assertRaises(ValueError) as context:
            Category(name="")
        self.assertEqual(str(context.exception), "Category name cannot be empty.")

    def test_whitespace_name(self):
        with self.assertRaises(ValueError) as context:
            Category(name="   ")
        self.assertEqual(str(context.exception), "Category name cannot be empty.")

    def test_property_is_read_only(self):
        category = Category(name="Test")
        with self.assertRaises(AttributeError):
            category.name = "New Name"


