class Weight:
    def __init__(self, kilograms: float) -> None:
        if kilograms < 0:
            raise ValueError("Weight cannot be negative")
        self.__kilograms = kilograms

    @property
    def kilograms(self) -> float:
        return self.__kilograms

    def __add__(self, other: "Weight") -> "Weight":
        if not isinstance(other, Weight):
            return NotImplemented
        return Weight(self.kilograms + other.kilograms)

    def __mul__(self, other: float) -> "Weight":
        if not isinstance(other, (int, float)):
            return NotImplemented
        return Weight(self.kilograms * other)
