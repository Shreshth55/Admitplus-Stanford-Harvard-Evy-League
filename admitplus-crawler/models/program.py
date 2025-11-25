from pydantic import BaseModel
from typing import Optional, Dict

class Program(BaseModel):
    id: int
    college_id: int
    degree_type: str  # UG | Masters | PhD
    name: str
    website: Optional[str] = None
    duration: Optional[str] = None
    requirements: Optional[Dict[str, str]] = {}
