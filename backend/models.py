from pydantic import BaseModel, model_validator
from typing import Optional, Literal
from datetime import date



class Users(BaseModel):
    user_id: int
    email: str
    password: str
    role: Literal["mom", "dad"]
    concieved_date: Optional[date] = None
    expected_delivery_date: Optional[date] = None
    babyname: Optional[str] = None
    partner_id: Optional[int] = None

    @model_validator(mode="after")
    def check_role_specific_fields(self) -> "Users":
        if self.role == "mom":
            if not self.concieved_date or not self.expected_delivery_date:
                raise ValueError("Moms must provide conception and expected delivery dates")
        elif self.role == "dad":
            if not self.partner_id:
                raise ValueError("Dads must be linked to a partner_id")
        return self





class BabyNameUpdate(BaseModel):
    babyname: Optional[str] = None