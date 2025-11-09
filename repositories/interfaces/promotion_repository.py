from typing import Protocol, List, Optional
from domain.models.promotion import Promotion

class PromotionRepository(Protocol):
    def add(self, promotion: Promotion) -> None:
        ...
    
    def get_by_id(self, promotion_id: int) -> Optional[Promotion]:
        ...
    
    def list_all(self) -> List[Promotion]:
        ...
