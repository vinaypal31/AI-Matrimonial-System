from fastapi import FastAPI , HTTPException , Depends , status
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from auth.dtos import UserRegisterSchema , UserLoginSchema , UpdatepasswordSchema, ForgotPasswordSchema, VerifyOtpSchema , ProfileCreateSchema, ProfileUpdateSchema
from model import User , Profile
from datetime import datetime , timedelta ,  timezone
import random , smtplib
from email.mime.text import MIMEText
from jose import JWTError , jwt
from fastapi.security import OAuth2PasswordBearer
import os
from dotenv import load_dotenv
from utils.db import get_db
from utils.helper import build_profile_text

load_dotenv()


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

otp_store = {}

def get_password_hashed(password: str):
    password = password[:72]
    return pwd_context.hash(password)

## User Register

def register_user(body: UserRegisterSchema , db: Session):
    existing_user = db.query(User).filter((User.username == body.username) | (User.email == body.email)).first()
    if existing_user:
        raise HTTPException(status_code=409 , detail="User alreay exisit for this username")
    
    hp = get_password_hashed(body.password)

    Newuser = User(
        name = body.name,
        email = body.email,
        gender = body.gender,
        username = body.username,
        hashed_password = hp,
        mobile = body.mobile,
        date_of_birth = body.date_of_birth,
        is_verified = body.is_verified
    )
    db.add(Newuser)
    db.commit()
    db.refresh(Newuser)

    return {"status" : "ok" , "user" : Newuser}


## User Login

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

SECRET_KEY=os.getenv("SECRET_KEY")
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

def verify_password(plain_password , hashed_password):
    plain_password = plain_password[:72]
    return pwd_context.verify(plain_password , hashed_password)

def get_user_by_username(username : str , db:Session):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=404 , detail="user not found")
    
    return user


def login_user(body: UserLoginSchema , db:Session):
    current_user = get_user_by_username(body.username , db)
    if not current_user:
        raise HTTPException(status_code=404  , detail="user not found for this username")
    
    verify_pass = verify_password(body.password , current_user.hashed_password)
    if not verify_pass:
        raise HTTPException(status_code=404 , detail="password not found")
    
    expire = datetime.now(timezone.utc) + timedelta(minutes = ACCESS_TOKEN_EXPIRE_MINUTES)

    token = jwt.encode({"user_id" : current_user.id , "exp" : expire}, SECRET_KEY , algorithm = ALGORITHM)
    return {"token": token , "message" : "You login Successful"}

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("user_id")
        if user_id is None:
          raise HTTPException(status_code=401, detail="Invalid token or expired token")

        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
          raise HTTPException(status_code=404, detail="User not found")

        return user

    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

## update user password


def update_user_password(body : UpdatepasswordSchema ,  db: Session):
    user = db.query(User).filter(User.username == body.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="User not found")
    
    if not pwd_context.verify(body.old_password , user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST , detail="Old password incorrect")

    hashed_password = pwd_context.hash(body.new_password)
    user.hashed_password = hashed_password

    db.commit()
    db.refresh(user)

    return {"message" : "Password update successfully"}


## forgot password send otp

def send_otp(body: ForgotPasswordSchema , db:Session):
    email = body.email
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN , detail="Email not registered")
    
    otp = str(random.randint(100000 , 999999))
    print(f"Generated Otp for {email}: {otp}")
    #otp_store[email] = otp
    user.otp =otp
    user.otp_expiry = datetime.now() + timedelta(minutes=10)
    db.commit()

    sender_email = os.getenv("MAIL_USERNAME")
    sender_pass = os.getenv("MAIL_PASSWORD")
    subject = "Your otp for password reset "
    msg = MIMEText(f"""Hello, Your OTP for password reset is: {otp} This OTP will expire in 10 minutes. Do not share this with anyone. Matrimonial App Team""")
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = email

    # try:

    #     with smtplib.SMTP("smtp.gmail.com" , 587) as server:
    #         server.starttls()
    #         server.login(sender_email , sender_pass)
    #         server.sendmail(sender_email , email , msg.as_string())

    # except Exception as e:
    #     raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR , detail=f"error sending email : {e}")
    
    return {"message" : "Otp send to email"}

## reset password

def reset_password(body: VerifyOtpSchema , db:Session):
    email = body.email
    otp = body.otp
    new_password = body.new_password
    
    user  = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST , detail="user not found")

    if  not user.otp or user.otp != otp:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST , detail="Invail or expired otp")
    
    if user.otp_expiry is None:
       raise HTTPException(status_code=400, detail="OTP not found")
    
    # make both UTC
    expiry = user.otp_expiry

    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)
    
    if datetime.now(timezone.utc) > expiry:
        user.otp = None
        user.otp_expiry = None
        db.commit()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="OTP expired")

    
    hashed_pwd = get_password_hashed(new_password)
    user.hashed_password = hashed_pwd

    user.otp = None
    user.otp_expiry = None
    db.commit()

    #del otp_store[email]
    return {"message" : "Password reset successfully"}


## Profile Create


def create_profile(body: ProfileCreateSchema , db:Session , current_user: User):
    ex_profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if ex_profile:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST , detail="Profile already exixist")
    
    new_profile = Profile(
        user_id = current_user.id,
        religion = body.religion,
        caste = body.caste,
        height = body.height,
        colour  =body.colour,
        education= body.education,
        occupation = body.occupation,
        income = body.income,
        marital_status = body.marital_status,
        location = body.location,
        hobbies = body.hobbies,
        interests = body.interests,
        partner_preference = body.partner_preference,
        about = body.about
    )

    new_profile.embedding_text = build_profile_text(new_profile)

    db.add(new_profile)
    db.commit()
    db.refresh(new_profile)

    return {"message" : "Profile created successfully" , "Profile" : new_profile}


def get_profile(db: Session , user_id: int):
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Profile not found")
    return profile

def update_profile(body:ProfileUpdateSchema , db:Session , user_id: int):
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Profile not found")
    
    for field , value in body.dict(exclude_unset=True).items():
        setattr(profile , field , value)
    
    profile.embedding_text = build_profile_text(profile)

    db.commit()
    db.refresh(profile)

    return {"message" : " Profile updated successfully" , "profile" : profile}


def delete_profile(db: Session , user_id: int):
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Profile not found")
    
    db.delete(profile)
    db.commit()

    return{"message": "Profile delete successfully"}


def find_matches(current_user, db):
    user_profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()

    matches = db.query(Profile).filter(
        Profile.location == user_profile.location,
        Profile.marital_status == "Single"
    ).all()

    return matches
