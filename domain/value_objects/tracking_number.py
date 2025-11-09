import re

class TrackingNumber:
    def __init__(self, value: str) -> None:
        if not re.match(r"^[A-Z0-9]{8,20}$", value):
            raise ValueError(f"Invalid tracking number format: {value}")
        self.__value = value

        
    @property
    def value(self) -> str: 
        return self.__value