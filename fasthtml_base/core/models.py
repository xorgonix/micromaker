from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

# Accept YYYY, YYYY-MM, YYYY-MM-DD, and optional time:
# YYYY-MM-DD HH:MM[:SS] (or ISO with 'T' and optional Z/offset)
DateOrDateTime = str

class SlugStr(str):
    """Slug validation for URL-safe strings"""
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    
    @classmethod
    def validate(cls, v):
        if not isinstance(v, str):
            raise ValueError('must be a string')
        import re
        if not re.match(r'^[a-z0-9]([a-z0-9-_]*[a-z0-9])?$', v):
            raise ValueError('must be a valid slug (lowercase, alphanumeric, hyphens, underscores)')
        return cls(v)

IdStr = SlugStr

class UserBase(BaseModel):
    username: str
    email: str
    is_admin: bool = False

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: int
    date_registered: datetime
    date_updated: datetime

class TimelineBase(BaseModel):
    slug: SlugStr
    title: str
    is_public: bool = True
    timezone: str = 'UTC'

class TimelineCreate(TimelineBase):
    owner_user_id: int

class TimelineOut(TimelineBase):
    id: int
    owner_user_id: int
    date_created: datetime
    date_updated: datetime

class EventTypeBase(BaseModel):
    slug: SlugStr
    label: str
    color_class: Optional[str] = None

class EventTypeCreate(EventTypeBase):
    timeline_id: int

class EventTypeOut(EventTypeBase):
    id: int
    timeline_id: int
    date_created: datetime
    date_updated: datetime

class EventBase(BaseModel):
    ext_id: IdStr
    text: str
    details: Optional[str] = None
    start_date: DateOrDateTime
    stop_date: Optional[DateOrDateTime] = None
    css_class: Optional[str] = None
    sort_key: int = 0

class EventIn(EventBase):
    timeline_slug: SlugStr
    type_slug: SlugStr

class EventCreate(EventBase):
    timeline_id: int
    type_id: int

class EventOut(EventBase):
    id: int
    timeline_id: int
    type_id: int
    type_slug: str
    date_created: datetime
    date_updated: datetime

class EventResponse(BaseModel):
    """Simplified event model for API responses"""
    ext_id: str
    type_slug: str
    text: str
    details: Optional[str]
    start_date: str
    stop_date: Optional[str]
    css_class: Optional[str]
    sort_key: int