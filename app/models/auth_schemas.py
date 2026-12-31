from pydantic import BaseModel, Field


class UserRegister(BaseModel):

    email: str = Field(
        min_length=5,
        max_length=255
    )

    password: str = Field(
        min_length=8,
        max_length=128
    )


class UserLogin(BaseModel):

    email: str

    password: str


class TokenResponse(BaseModel):

    access_token: str

    token_type: str = "bearer"
