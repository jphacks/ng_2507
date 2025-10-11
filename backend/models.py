from pydantic import BaseModel, model_validator, EmailStr, Field
from typing import Literal, Optional
from datetime import date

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
    role: Literal["mom", "dad"]
    concieved_date: Optional[date] = None
    expected_delivery_date: Optional[date] = None
    babyname: Optional[str] = None
    partner_id: Optional[int] = None # Stores the linked partner's user_id

    # Custom validator for role-dependent data (mandatory fields)
    @model_validator(mode="after")
    def check_role_specific_fields(self) -> "Users":
        if self.role == "mom":
            if not self.concieved_date or not self.expected_delivery_date:
                raise ValueError("Moms must provide conception and expected delivery dates.")
        elif self.role == "dad":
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

# --- Gemini スキーマ定義 ---
class MessageRequest(BaseModel):
    """
    リクエストボディのスキーマ: ユーザーから受け取る元のメッセージ
    Schema for the request body: the original message from the user.
    """
    message: str

class MessageResponse(BaseModel):
    """
    レスポンスボディのスキーマ: 変換後のメッセージ
    Schema for the response body: the converted message.
    """
    converted_message: str