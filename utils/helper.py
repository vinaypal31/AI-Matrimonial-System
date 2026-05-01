from fastapi import Request , HTTPException , Depends , status
from passlib.context import CryptContext
from jose import JWTError , jwt
from sqlalchemy.orm import Session
from utils.db import get_db 
from model import User , Profile
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os


SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated = "auto")

def is_authenticated(req: Request , db:Session=Depends(get_db)):
    token = req.headers.get("authorization")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED , detail={"error" : " you are not authorization"})
    
    token = token.split(" ")[-1]
    try:
        data = jwt.decode(token, SECRET_KEY , algorithms=[ALGORITHM])
        print("Decoded jwt payload:" , data)

    except jwt.PyJWKError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED , detail={"error" : "invalid user"})
    
    username = data.get("username")
    if not username:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED , detail={"error" : "you are not authorised"})
    
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail={"error" : "user not found"})
    
    return user


def build_profile_text(profile: Profile):
    """profile ke data ko ai readable text me convert karta h """
    return f"""
    Religion {profile.religion}
    Caste {profile.caste}
    Eduction {profile.education}
    Occupation {profile.occupation}
    Martial_status { profile.marital_status}
    Location {profile.location}
    About {profile.about}
    Hobbies {profile.hobbies}
    Interests {profile.interests}
    Partner Preference {profile.partner_preference}
    """

def find_best_matches(current_profile, all_profile, top_n=5):
    documents = []
    profile_map = []

    for p in all_profile:
        if p.id != current_profile.id and p.embedding_text:
            documents.append(p.embedding_text)
            profile_map.append(p)

    if not documents:
        return []

    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform(
        [current_profile.embedding_text] + documents
    )

    similarities = cosine_similarity(vectors[0:1], vectors[1:])[0]

    result = []

    for profile, score in zip(profile_map, similarities):
        result.append({
            "profile_id": profile.id,
            "user_id": profile.user_id,
            "match_percentage": round(score * 100, 2)
        })

    return sorted(result, key=lambda x: x["match_percentage"], reverse=True)[:top_n]

