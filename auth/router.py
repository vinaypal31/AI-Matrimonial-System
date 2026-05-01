from fastapi import APIRouter ,  Depends , Request
from sqlalchemy.orm import Session
from auth.dtos import UserLoginSchema , UserRegisterSchema , UpdatepasswordSchema , ForgotPasswordSchema , ProfileCreateSchema , ProfileUpdateSchema , VerifyOtpSchema, SendInterstSchema , RespondInterstSchema
from auth.authcontroller import *
from utils.db import get_db
from auth.authcontroller import get_current_user
from utils.helper import find_best_matches
from model import Profile, User , InterestRequest

auth_router = APIRouter()
profile_router = APIRouter()

# ================== REGISTER THE USER ==============

## REGISTER USER

@auth_router.post("/register")
def register(body: UserRegisterSchema , db:Session=Depends(get_db)):
    return register_user(body , db)

## LOGIN THE USER
@auth_router.post("/login")
def login(body:UserLoginSchema , db:Session=Depends(get_db)):
    return login_user(body , db)

## UPDATE Password
@auth_router.put("/update")
def update_password(body: UpdatepasswordSchema ,db:Session=Depends(get_db)):
    return update_user_password(body, db)

## FORGOT PASSWORD

@auth_router.post("/forgot")
def forgot_password(body: ForgotPasswordSchema , db: Session=Depends(get_db)):
    return send_otp(body , db)

## RESET PASSWORD

@auth_router.post("/reset")
def resetpassword(body: VerifyOtpSchema , db:Session=Depends(get_db)):
    return reset_password(body , db)


# ===================== USER PROFILE ==============================

## CREATE USER PROFILE
@profile_router.post("/create")
def create(body: ProfileCreateSchema , db:Session=Depends(get_db) , current_user: User=Depends(get_current_user)):
    return create_profile(body , db , current_user)

## READ USER PROFILE
@profile_router.get("/read")
def read(db:Session=Depends(get_db) , user=Depends(get_current_user)):
    return get_profile(db , user.id)

## UPDATE USER PROFILR
@profile_router.put("/update_profile")
def update(body: ProfileUpdateSchema , db:Session=Depends(get_db) , user=Depends(get_current_user)):
    return update_profile(body , db ,user.id)

## DELETE USER PROFILE
@profile_router.delete("/delete")
def delete(db:Session=Depends(get_db) , user=Depends(get_current_user)):
    return delete_profile(db , user.id)


@profile_router.get("/match")
def match_profiles(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    current_profile = db.query(Profile).filter(
        Profile.user_id == current_user.id
    ).first()

    if not current_profile or not current_profile.embedding_text:
        return {"message": "Please complete your profile with interests first"}

    all_profiles = db.query(Profile).join(User).filter(
        Profile.user_id != current_user.id,
        User.gender != current_user.gender
    ).all()

    matches = find_best_matches(current_profile, all_profiles)

    return {
        "username": current_user.username,
        "matches": [
           {
              "profile_id": m["profile_id"],
              "user_id": m["user_id"],
              "match_percentage": m["match_percentage"]
            }
            for m in matches
        ]
    }


@profile_router.post("/interest/send")
def send_intrest(
    body: SendInterstSchema,
    db: Session= Depends(get_db),
    current_user : User = Depends(get_current_user)
):
    receiver = db.query(User).filter(User.id == body.receiver_id).first()
    if not receiver:
        raise HTTPException(status_code=404, detail="Receiver not found")
    
    if receiver.id == current_user.id:
        raise HTTPException(status_code=400 , detail="You cannot send interst to yourself")
    
    existing = db.query(InterestRequest).filter(InterestRequest.sender_id == current_user.id, InterestRequest.receiver_id == receiver.id).first()

    if existing:
        return {"message" : "Intrest already sent"}
    
    new_request = InterestRequest(
        sender_id = current_user.id, 
        receiver_id = receiver.id
    )

    db.add(new_request)
    db.commit()

    return{"message" : "Intrest sent successfully"}

@profile_router.get("/interest/received")
def received_request(
    db: Session = Depends(get_db),
    current_user : User = Depends(get_current_user)
):
    request = db.query(InterestRequest).filter(InterestRequest.receiver_id == current_user.id).all()

    return request

@profile_router.put("/interest/respond")
def respond_interest(
    body: RespondInterstSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    req = db.query(InterestRequest).filter(
        InterestRequest.id == body.request_id,
        InterestRequest.receiver_id == current_user.id
    ).first()

    if not req:
        raise HTTPException(status_code=404, detail="Request not found")

    if body.action not in ["accept", "reject"]:
        raise HTTPException(status_code=400, detail="Invalid action")

    req.status = body.action
    db.commit()

    reverse = db.query(InterestRequest).filter(
        InterestRequest.sender_id == current_user.id,
        InterestRequest.receiver_id == req.sender_id,
        InterestRequest.status == "accepted"
    ).first()

    if reverse and req.status == "accept":
        return {
            "message": "It's a Match ❤️",
            "matched_user_id": req.sender_id
        }

    return {"message": f"Interest {body.action}ed"}
