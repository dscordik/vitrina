from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator,EmailStr
from app.slugs import check_slug

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length = 8, max_length = 72)
    first_name: str | None = Field(default = None, max_length = 100)

    @field_validator('email', mode = 'before')
    @classmethod
    def normal_email(cls, value):
        return value.strip().lower() if isinstance(value, str) else value

    @field_validator('password')
    @classmethod
    def password_validate(cls, value: str):
        if len(value.encode('utf-8')) > 72:
            raise ValueError('Пароль слишком длинный')
        return value

    @field_validator('first_name', mode = 'before')
    @classmethod
    def clean_first_name(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    @field_validator('email', mode = 'before')
    @classmethod
    def norm_email(cls, value):
        return value.strip().lower() if isinstance(value, str) else value

class Token(BaseModel):
    access_token: str
    token_type: str

class UserOut(BaseModel):
    id: int
    email: str
    first_name: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes = True)

class BusinessCreate(BaseModel):
    name: str = Field(min_length = 1, max_length = 100)
    slug: str

    @field_validator('slug')
    @classmethod
    def slug_validate(cls, value: str):
        error = check_slug(value)
        if error:
            raise ValueError(error)
        return value

    @field_validator('name', mode = 'before')
    @classmethod
    def strip_name(cls, value):
        return value.strip() if isinstance(value, str) else value

    @field_validator('slug', mode = 'before')
    @classmethod
    def normalize_slug(cls, value):
        return value.strip().lower() if isinstance(value, str) else value


class BusinessRename(BaseModel):
    name: str = Field(min_length = 1, max_length = 100)

    @field_validator('name', mode = 'before')
    @classmethod
    def strip_name(cls, value):
        return value.strip() if isinstance(value, str) else value

class BusinessOut(BaseModel):
    id: int
    name: str
    slug: str
    created_at: datetime

    model_config = ConfigDict(from_attributes = True)