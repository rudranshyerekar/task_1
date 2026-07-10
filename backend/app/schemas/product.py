"""
Pydantic v2 schemas for Product request/response validation.
"""

from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ProductRead(BaseModel):
    """Schema returned when reading a Product record."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    therapeutic_area: str | None = None
    created_at: datetime
    updated_at: datetime
