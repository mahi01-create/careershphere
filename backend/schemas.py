from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    stream: str | None = None
    interests: str | None = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class ProfileUpdate(BaseModel):
    name: str | None = None
    stream: str | None = None
    interests: str | None = None


class PasswordChange(BaseModel):
    current_password: str
    new_password: str


class CareerRequest(BaseModel):
    stream: str | None = None
    interests: str | None = None
    subjects: str | None = None
    skills: str | None = None
    grade: str | None = None


class CareerQuiz(BaseModel):
    likes_programming: bool
    likes_math: bool
    likes_design: bool


class ChatRequest(BaseModel):
    question: str
    last_topic: str | None = None
    history: list[dict] | None = None


class InterestInput(BaseModel):
    interests: list[str]


class StreamRequest(BaseModel):
    stream: str | None = None
    interest: str | None = None
    answers: list[int] | None = None


class DegreeRequest(BaseModel):
    stream: str | None = None
    query: str | None = None
    subject: str | None = None


class DashboardRequest(BaseModel):
    email: str | None = None
    user_id: int | None = None


class ReportRequest(BaseModel):
    email: str | None = None
    user_id: int | None = None


class ContactCreate(BaseModel):
    name: str
    email: EmailStr
    message: str
    subject: str | None = None
