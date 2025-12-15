from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class UserCreate(BaseModel):
    username: str
    email: Optional[str]
    password: Optional[str]

class UserOut(BaseModel):
    id: str
    username: str
    trainer_level: int
    current_xp: int

    class Config:
        orm_mode = True

class PlatformLinkIn(BaseModel):
    platform_type: str
    platform_id: str
    display_name: Optional[str]

class MMRFetchIn(BaseModel):
    platform_link_id: str

class RecommendationIn(BaseModel):
    user_id: str
    playlist: str
    diagnostic_tag: str

class TrainingPackOut(BaseModel):
    id: int
    pack_code: str
    name: str
    creator: Optional[str]
    suggested_rank: Optional[str]
    xp_reward: int

    class Config:
        orm_mode = True
