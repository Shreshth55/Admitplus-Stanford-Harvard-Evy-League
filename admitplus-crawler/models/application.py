from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class Application(BaseModel):
    id: int
    program_id: int
    system: Optional[str] = None
    deadline: Optional[str] = None
    materials: List[str] = []
    essays: List[str] = []
    valid_from: Optional[str] = None
    valid_to: Optional[str] = None
    is_current: bool = True
