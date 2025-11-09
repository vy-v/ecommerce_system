import re

class PromotionCode:
    def __init__(self, code: str) -> None:
        if not code: 
            raise ValueError("Invalid promotion code format.")
            
        code_upper = code.upper() 
        
        if not re.match(r"^[A-Z0-9]{5,20}$", code_upper): 
            raise ValueError("Invalid promotion code format.")
        
        self.__value = code_upper

    @property
    def value(self) -> str:
        return self.__value
