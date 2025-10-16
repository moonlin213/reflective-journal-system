from pydantic import BaseModel
from typing import Optional


class DictItem(BaseModel):
    id: Optional[int] = None
    code: str
    label: str
    label_zh: Optional[str] = None
    active: bool

    model_config = {
        "from_attributes": True
    }

