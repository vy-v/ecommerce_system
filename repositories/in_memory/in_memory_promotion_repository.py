from typing import Dict, List, Optional
from domain.models.promotion import Promotion
from repositories.interfaces.promotion_repository import PromotionRepository

class InMemoryPromotionRepository(PromotionRepository):
    def __init__(self) -> None:
        self.promotions: Dict[int, Promotion] = {}

    def add(self, promotion: Promotion) -> None:
        self.promotions[promotion.promotion_id] = promotion

    def get_by_id(self, promotion_id: int) -> Optional[Promotion]:
        return self.promotions.get(promotion_id)

    def list_all(self) -> List[Promotion]:
        return list(self.promotions.values())
