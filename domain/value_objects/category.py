class Category:
    def __init__(self, name: str) -> None:
        if not name.strip():
            raise ValueError("Category name cannot be empty.")
        self.__name = name.strip().title()

    @property
    def name(self) -> str: 
        return self.__name