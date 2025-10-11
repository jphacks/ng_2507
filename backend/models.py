# backend/models.py

from pydantic import BaseModel, model_validator, EmailStr, Field
from typing import Literal, Optional
from datetime import date, datetime

# --- 1. Mixin Model for Dad's Sign-up Input ---
# This model holds the partner credentials required *only* during the POST request
class DadSignUpInput(BaseModel):
    """Temporary fields for Dad registration to link to a Mom account."""
    partner_email: Optional[EmailStr] = Field(None, description="Email of the partner (mom) for verification.")
    partner_password: Optional[str] = Field(None, description="Password of the partner for verification.")


# --- 2. Core User Model (Database/Response Structure) ---
class Users(BaseModel):
    """Defines the structure of a user record in the database."""
    # DB assigns user_id, thus Optional on input
    user_id: Optional[int] = None 
    email: EmailStr
    password: str
    mom_or_dad: Literal["mom", "dad"]
    concieved_date: Optional[date] = None
    expected_delivery_date: Optional[date] = None
    babyname: Optional[str] = None
    partner_id: Optional[int] = None # Stores the linked partner's user_id

    # Custom validator for role-dependent data (mandatory fields)
    @model_validator(mode="after")
    def check_role_specific_fields(self) -> "Users":
        if self.mom_or_dad == "mom":
            if not self.concieved_date or not self.expected_delivery_date:
                raise ValueError("Moms must provide conception and expected delivery dates.")
        elif self.mom_or_dad == "dad":
            if self.partner_id is None:
                # The router must ensure this is set successfully after partner verification.
                raise ValueError("Dads must be linked to a partner_id after successful verification.")
        return self


# --- 3. Combined Input Model for User (dads) Creation ---
class UserCreate(Users, DadSignUpInput):
    """The complete input model for the POST /user endpoint."""
    pass


# --- 4. Login Input Model ---
class UserLogin(BaseModel):
    """Minimal input model for the POST /user/login endpoint."""
    email: EmailStr
    password: str


# --- 5. Babyname Input Model---
class BabyNameUpdate(BaseModel):
    """Model for updating only the baby name (e.g., via a PATCH request)."""
    babyname: Optional[str] = None


# --- 6. Token Response Model ---
class TokenData(BaseModel):
    user_id: Optional[int] = None
    role: Optional[str] = None


class Message(BaseModel):
    """Defines the structure of a message record stored in the database."""
    message_id: Optional[int] = None
    sender_id: int = Field(..., description="The user_id of the person who sent the message.")
    recipient_id: int = Field(..., description="The user_id of the person who received the message (usually the partner).")
    original_content: str = Field(..., description="The original message content from the sender.")
    # This field stores the AI-converted content, if the conversion feature was used.
    converted_content: Optional[str] = Field(None, description="The AI-softened version of the message, if conversion was applied.")
    sent_at: Optional[datetime] = Field(None, description="Timestamp when the message was recorded.")
    is_read: bool = Field(False, description="Whether the recipient has read the message.")


class MessageCreate(BaseModel):
    """Input model for creating a new message."""
    recipient_id: int = Field(..., description="The user_id of the intended recipient (partner).")
    content: str = Field(..., min_length=1, description="The message content to be sent.")
    # Optional field to indicate if the message should be stored with its converted version.
    converted_content: Optional[str] = Field(None, description="Optional: The AI-softened version, if pre-processed by the client.")


class MessageResponseWithSender(Message):
    """Response model for retrieving messages, including the sender's role for context."""
    sender_role: Literal["mom", "dad"] = Field(..., description="The role of the message sender.")
    # We omit 'password' from the response if we were to combine with Users, but since we inherit from Message, this is fine.




# --- Gemini スキーマ定義 ---

class MessageRequest(BaseModel):
    """
    ユーザーから送信されるメッセージ本文のリクエストモデル
    """
    message: str = Field(..., min_length=1, description="変換対象のメッセージ本文")

class MessageResponse(BaseModel):
    """
    AIによって優しく変換されたメッセージのレスポンスモデル
    """
    converted_message: str = Field(..., description="優しく変換されたメッセージ本文")


# --- Aggression Check Models (NEW) ---

class AggressionCheckRequest(BaseModel):
    """
    メッセージの攻撃性チェック用リクエストモデル (MessageRequestと同じ構造)
    """
    message: str = Field(..., min_length=1, description="攻撃性チェック対象のメッセージ本文")

class AggressionCheckResponse(BaseModel):
    """
    メッセージの攻撃性チェック結果のレスポンスモデル
    """
    is_aggressive: bool = Field(..., description="メッセージが攻撃的であるか (True/False)")
    
    # オプション：攻撃的だった場合に、なぜそう判断されたかの詳細
    reason: str = Field(default="", description="攻撃的と判断された場合の説明")