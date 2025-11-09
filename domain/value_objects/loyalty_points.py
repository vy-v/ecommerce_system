from typing import Union

class LoyaltyPoints:
    def __init__(self, points: int) -> None:
        if points < 0:
            raise ValueError("Loyalty points cannot be negative.")
        self.__points = points

    @property
    def points(self) -> int:
        return self.__points

    def __add__(self, other: Union[int, "LoyaltyPoints"]) -> "LoyaltyPoints":
        if isinstance(other, int):
            return LoyaltyPoints(self.points + other)
        if isinstance(other, LoyaltyPoints):
            return LoyaltyPoints(self.points + other.points)
        raise TypeError("Unsupported type for addition")

    def __sub__(self, other: Union[int, "LoyaltyPoints"]) -> "LoyaltyPoints":
        if isinstance(other, int):
            result = self.points - other
        elif isinstance(other, LoyaltyPoints):
            result = self.points - other.points
        else:
            raise TypeError("Unsupported type for subtraction")
        if result < 0:
            result = 0
        return LoyaltyPoints(result)

    def __lt__(self, other: Union[int, "LoyaltyPoints"]) -> bool:
        if isinstance(other, int):
            return self.points < other
        if isinstance(other, LoyaltyPoints):
            return self.points < other.points
        raise TypeError("Unsupported type for comparison")

    def __ge__(self, other: Union[int, "LoyaltyPoints"]) -> bool:
        return not self.__lt__(other)
