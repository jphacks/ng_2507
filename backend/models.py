# backend/models.py

from pydantic import BaseModel, model_validator, EmailStr, Field
from typing import Literal, Optional, List, Dict, Union
from datetime import datetime, date

class DadSignUpInput(BaseModel):
    partner_email: Optional[EmailStr] = Field(None, description="Email of the partner (mom) for verification.")
    partner_password: Optional[str] = Field(None, description="Password of the partner for verification.")

class Users(BaseModel):
    user_id: Optional[int] = None 
    email: EmailStr
    password: str 
    mom_or_dad: Literal["mom", "dad"]
    concieved_date: Optional[date] = None
    expected_delivery_date: Optional[date] = None
    babyname: Optional[str] = None
    partner_id: Optional[int] = None

    @model_validator(mode="after")
    def check_role_specific_fields(self) -> "Users":
        return self
    
    class Config:
        from_attributes = True

class UserCreate(Users, DadSignUpInput):
    pass

class UserLogin(BaseModel):
    email: EmailStr
    password: str
    
class UserSafeResponse(BaseModel):
    user_id: int
    email: str
    mom_or_dad: Literal["mom", "dad"]
    partner_id: Optional[int] = None


class UserIdRequest(BaseModel):
    user_id: int = Field(..., description="操作対象のユーザーID")

class BabyNameUpdate(BaseModel):
    user_id: int = Field(..., description="操作対象のユーザーID") 
    babyname: str = Field(..., description="新しい赤ちゃんの名前")

class Token(BaseModel):
    access_token: str
    token_type: str
    message: Optional[str] = None

class UserProfile(Token, Users):
    message: str = Field(default="", description="成功メッセージ") 

class DBChatMessageCreate(BaseModel):
    content: str = Field(..., max_length=1000, description="メッセージのテキスト内容")

class DBChatMessageResponse(BaseModel):
    message_id: int
    sender_id: int
    receiver_id: int
    content: str
    timestamp: datetime
    is_read: bool

    class Config:
        from_attributes = True

class MessageRequest(BaseModel):
    message: str = Field(..., description="変換対象のメッセージ本文")

class MessageResponse(BaseModel):
    converted_message: str = Field(..., description="優しく変換されたメッセージ本文")

class AggressionCheckRequest(BaseModel):
    message: str = Field(..., min_length=1, description="攻撃性チェック対象のメッセージ本文")

class AggressionCheckResponse(BaseModel):
    is_aggressive: bool = Field(..., description="メッセージが攻撃的であるか (True/False)")
    reason: str = Field(default="", description="攻撃的と判断された場合の説明")

class TokenData(BaseModel):
    user_id: Optional[int] = None
    role: Optional[str] = None