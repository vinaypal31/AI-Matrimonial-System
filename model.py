from sqlalchemy import Column, Integer, String, Boolean, Date, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship
from utils.db import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    username = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    gender = Column(String)
    date_of_birth = Column(Date)
    mobile = Column(String, unique=True)

    otp = Column(String)
    otp_expiry = Column(DateTime)
    is_verified = Column(Boolean, default=False)

    profile = relationship("Profile", back_populates="user", uselist=False)


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)

    religion = Column(String)
    caste = Column(String)
    height = Column(String)
    colour = Column(String)
    education = Column(String)
    occupation = Column(String)
    income = Column(String)
    marital_status = Column(String)
    location = Column(String)

    hobbies = Column(Text)
    interests = Column(Text)

    partner_preference = Column(Text)  # important for matching

    about = Column(Text)
    embedding_text = Column(Text)

    user = relationship("User", back_populates="profile")


class InterestRequest(Base):
    __tablename__ = "interest_requests"

    id = Column(Integer, primary_key=True)
    sender_id = Column(Integer, ForeignKey("users.id"))
    receiver_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String, default="pending")  # pending / accepted / rejected