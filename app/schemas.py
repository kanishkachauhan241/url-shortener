from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, HttpUrl, Field

class URLCreate(BaseModel):
    original_url: HttpUrl
    custom_alias: Optional[str] = Field(None, min_length=3, max_length=10, pattern="^[a-zA-Z0-9_-]+$")
    expires_at: Optional[datetime] = None

class URLResponse(BaseModel):
    short_code: str
    short_url: str
    original_url: str
    created_at: datetime

class ClickDetail(BaseModel):
    clicked_at: datetime
    user_agent: Optional[str]
    ip_address: Optional[str]

class URLStats(BaseModel):
    short_code: str
    original_url: str
    total_clicks: int
    recent_clicks: List[ClickDetail]