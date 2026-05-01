from pydantic import BaseModel , EmailStr , Field
from datetime import date

class UserRegisterSchema(BaseModel):

    name : str
    email : EmailStr
    gender: str = Field(pattern="^(Male|Female|Other)$")
    username : str
    password : str = Field(min_length=6)
    mobile: str | None = Field(default=None, min_length=10, max_length=10)
    date_of_birth : date | None = None
    is_verified :bool=False

class UserLoginSchema(BaseModel):

    username : str
    password : str = Field(min_length=6)


class UpdatepasswordSchema(BaseModel):

    username : str
    old_password : str = Field(min_length=6)
    new_password : str = Field(min_length=6)

class ForgotPasswordSchema(BaseModel):

    email : EmailStr

class VerifyOtpSchema(BaseModel):

    email : EmailStr
    otp : str
    new_password : str = Field(min_length=6)


class ProfileCreateSchema(BaseModel):

    religion : str
    caste : str
    height : str
    colour : str
    education : str
    occupation : str
    income : str
    marital_status : str
    location : str
    about: str
    hobbies: str
    interests: str 
    partner_preference: str 

class ProfileUpdateSchema(BaseModel):
    religion: str | None = None
    caste: str | None = None
    height: str | None = None
    colour: str | None = None
    education: str | None = None
    occupation: str | None = None
    income: str | None = None
    marital_status: str | None = None
    location: str | None = None
    about: str | None = None

    hobbies: str | None = None
    interests: str | None = None
    partner_preference: str | None = None


class SendInterstSchema(BaseModel):
    receiver_id :  int 

class RespondInterstSchema(BaseModel):
    request_id : int
    action: str # accept or reject
    
