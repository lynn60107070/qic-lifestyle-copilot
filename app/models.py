from pydantic import BaseModel
from typing import List, Optional

class Card(BaseModel):
    id: str
    title: str
    category: str
    detail: str
    because: List[str]
    loyalty_points: int
    cta: str
    action: str
    payload: dict

class RecommendRequest(BaseModel):
    user_id: str
    context_time: Optional[str] = None
    context_area: Optional[str] = None

class ActionRequest(BaseModel):
    user_id: str
    card_id: str
