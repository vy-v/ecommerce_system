class TaxRate:
    def __init__(self, rate: float) -> None:
        if rate < 0:
            raise ValueError("Tax rate cannot be negative")
        self.__rate = rate

    @property
    def rate(self) -> float:
        return self.__rate
