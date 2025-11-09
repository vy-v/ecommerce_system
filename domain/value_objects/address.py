class Address:
    def __init__(self, street: str, city: str, zip_code: str) -> None:
        if not street or not city or not zip_code:
            raise ValueError("Address fields cannot be empty.")
        self.__street = street
        self.__city = city
        self.__zip_code = zip_code
        
    @property
    def street(self) -> str: 
        return self.__street
    
    @property
    def city(self) -> str: 
        return self.__city
    
    @property
    def zip_code(self) -> str:
        return self.__zip_code
    