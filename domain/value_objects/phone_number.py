import re

class PhoneNumber:
    def __init__(self, number: str) -> None:
        if not re.match(r"^(\+?\d{7,15}|\d{3}-\d{4})$", number):
            raise ValueError(f"Invalid phone number: {number}")
        self.__number = number

    @property
    def number(self) -> str: 
        return self.__number