from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, HttpUrl
from bson import ObjectId

from .organization import PyObjectId


class UrlBase(BaseModel):
    original_url: HttpUrl
    title: Optional[str] = None
    description: Optional[str] = None
    is_active: bool = True
    expires_at: Optional[datetime] = None


class UrlCreate(UrlBase):
    custom_short_code: Optional[str] = Field(None, min_length=3, max_length=20)


class UrlUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    expires_at: Optional[datetime] = None


class UrlInDB(UrlBase):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    organization_id: PyObjectId
    user_id: PyObjectId
    short_code: str
    click_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class Url(UrlInDB):
    pass


class UrlResponse(BaseModel):
    id: str = Field(alias="_id")
    original_url: str
    short_code: str
    short_url: str
    title: Optional[str] = None
    description: Optional[str] = None
    click_count: int
    is_active: bool
    created_at: datetime
    expires_at: Optional[datetime] = None

    class Config:
        populate_by_name = True


class UrlClick(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    url_id: PyObjectId
    organization_id: PyObjectId
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    referrer: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    clicked_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}