from pydantic import BaseModel, Field
from datetime import datetime
from pydantic import ConfigDict

class DocumentCreate(BaseModel):
    title: str = Field(
        min_length=1,
        max_length=255
    )
    content: str = Field(min_length=1)

class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str = Field(min_length=1)
    created_at: datetime

class DocumentPageResponse(BaseModel):
    items: list[DocumentResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

class DocumentNotFoundError(Exception):
    pass