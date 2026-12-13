from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, field_validator

class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True, allow_inf_nan=False)

class Intake(Strict):
    target: str = Field(min_length=2, max_length=500)
    current_skills: str = Field(default='', max_length=4000)
    experience: Literal['beginner','intermediate','advanced']
    availability: str = Field(min_length=1,max_length=500)
    preference: Literal['videos','reading','projects','mixed'] = 'mixed'

class Profile(Strict):
    target: str = Field(min_length=2,max_length=180)
    skills: list[str] = Field(max_length=80)
    weekly_hours: float | None = Field(default=None, gt=0,le=168)
    uncertainty: str = Field(default='',max_length=500)

class Topic(Strict):
    id: str = Field(pattern=r'^[a-z0-9][a-z0-9_-]{0,63}$')
    title: str = Field(min_length=1,max_length=120)
    description: str = Field(min_length=1,max_length=600)
    why: str = Field(min_length=1,max_length=500)
    parent: str | None = None
    prerequisites: list[str] = Field(default_factory=list,max_length=30)
    hours: float = Field(gt=0,le=500)
    importance: int = Field(ge=1,le=5)
    concepts: list[str] = Field(default_factory=list,max_length=12)

class SkillGraph(Strict):
    target: str = Field(min_length=2,max_length=180)
    topics: list[Topic] = Field(min_length=1,max_length=80)

class Match(Strict):
    id: str
    gap: Literal['known','partial','missing']
    reason: str = Field(min_length=1,max_length=500)

class Matches(Strict):
    matches: list[Match] = Field(max_length=80)

class Account(Strict):
    email: str = Field(min_length=5,max_length=254)
    password: str = Field(min_length=8,max_length=128)
    @field_validator('email')
    @classmethod
    def valid_email(cls,v):
        if v.count('@') != 1 or not all(v.split('@')) or '.' not in v.split('@')[1] or any(c.isspace() for c in v): raise ValueError('Enter a valid email address')
        return v.lower()

class Progress(Strict):
    status: Literal['not_started','in_progress','completed'] | None = None
    minutes: int = Field(default=0,ge=0,le=1440)
    note: str = Field(default='',max_length=500)
    concepts_done: list[str] | None = Field(default=None,max_length=12)

class ScheduleUpdate(Strict):
    availability: str = Field(min_length=1,max_length=500)
