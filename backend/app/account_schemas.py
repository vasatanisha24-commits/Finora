from pydantic import BaseModel, Field, field_validator


class Credentials(BaseModel):
    username: str = Field(min_length=3, max_length=40, pattern=r'^[a-z0-9][a-z0-9_.-]{2,39}$')
    password: str = Field(min_length=1, max_length=128)

    @field_validator('username', mode='before')
    @classmethod
    def normalize_username(cls, value):
        return value.strip().lower() if isinstance(value, str) else value


class Registration(Credentials):
    password: str = Field(min_length=12, max_length=128)
    display_name: str = Field(min_length=1, max_length=80)

    @field_validator('display_name', mode='before')
    @classmethod
    def trim_display_name(cls, value):
        return value.strip() if isinstance(value, str) else value


class AccountPublic(BaseModel):
    id: int
    username: str
    display_name: str

class ProfileUpdate(BaseModel):
    display_name: str = Field(min_length=1,max_length=80)

    @field_validator('display_name',mode='before')
    @classmethod
    def trim_display_name(cls,value):
        return value.strip() if isinstance(value,str) else value

class PasswordChange(BaseModel):
    current_password: str = Field(min_length=1,max_length=128)
    new_password: str = Field(min_length=12,max_length=128)
