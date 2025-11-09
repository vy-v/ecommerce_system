from domain.value_objects.email import Email

class Supplier:
    def __init__(self, supplier_id: int, name: str, email: Email, reliability_score: float) -> None:
        if not name.strip():
            raise ValueError("Supplier name cannot be empty.")
        if not 0 <= reliability_score <= 5:
            raise ValueError("Reliability score must be between 0 and 5.")

        self.__supplier_id = supplier_id
        self.__name = name.strip()
        self.__email = email
        self.__reliability_score = reliability_score

    @property
    def supplier_id(self) -> int:
        return self.__supplier_id

    @property
    def name(self) -> str:
        return self.__name

    @property
    def email(self) -> Email:
        return self.__email

    @property
    def reliability_score(self) -> float:
        return self.__reliability_score
    
    def update_reliability_score(self, new_score: float) -> None:
        if not 0 <= new_score <= 5:
            raise ValueError("Reliability score must be between 0 and 5.")
        self.__reliability_score = new_score
        
    def __repr__(self) -> str:
        return (
            f"Supplier(id={self.__supplier_id}, name='{self.__name}', "
            f"email='{self.__email.value}', reliability={self.__reliability_score})"
        )
