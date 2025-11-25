from pydantic import BaseModel
from typing import List, Optional

class University(BaseModel):
    id: int
    name: str
    aliases: List[str]
    location: str
    website: str
    founded_year: Optional[int] = None
    logo_url: Optional[str] = None
