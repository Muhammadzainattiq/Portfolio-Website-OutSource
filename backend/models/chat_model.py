from pydantic import BaseModel, EmailStr

class ChatRequest(BaseModel):
    user_id: str
    message: str

class SendEmailRequest(BaseModel):
    to: EmailStr
    subject: str
    body: str
    is_html: bool = True
    cc: list[EmailStr] | None = None
    bcc: list[EmailStr] | None = None