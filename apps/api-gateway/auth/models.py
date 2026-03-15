from pydantic import BaseModel, EmailStr


class TokenPayload(BaseModel):
    sub: str
    email: str
    role: str
    iat: int
    exp: int
    jti: str | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    workspace_name: str


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    role: str
