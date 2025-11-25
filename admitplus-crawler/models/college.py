from pydantic import BaseModel
from typing import Optional

class College(BaseModel):
    id: int
    university_id: int
    name: str
    website: Optional[str] = None
    description: Optional[str] = None
