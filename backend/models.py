from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String, nullable=True)
    password = Column(String, nullable=False)
    is_frozen = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    credits = relationship("Credit", back_populates="user", uselist=False)
    payments = relationship("Payment", back_populates="user")
    diagrams = relationship("Diagram", back_populates="user")
    user_promos = relationship("UserPromo", back_populates="user")

class Credit(Base):
    __tablename__ = "credits"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    credits = Column(Integer, default=5)
    
    user = relationship("User", back_populates="credits")

class PromoCode(Base):
    __tablename__ = "promo_codes"
    
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True, nullable=False)
    credits = Column(Integer, nullable=False)
    expiry = Column(DateTime, nullable=True)
    max_uses = Column(Integer, nullable=True)
    used_by_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

class Payment(Base):
    __tablename__ = "payments"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    credits_added = Column(Integer, nullable=False)
    amount = Column(Float, nullable=False)
    method = Column(String, nullable=False)
    status = Column(String, nullable=False)
    transaction_id = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="payments")

class UserPromo(Base):
    __tablename__ = "user_promos"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    code = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="user_promos")

class Diagram(Base):
    __tablename__ = "diagrams"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    prompt = Column(Text, nullable=False)
    json_data = Column(Text, nullable=False)
    mermaid_code = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="diagrams")

class AboutOwner(Base):
    __tablename__ = "about_owner"
    
    id = Column(Integer, primary_key=True, index=True)
    profile_image = Column(String, nullable=True)
    full_name = Column(String, nullable=False)
    title = Column(String, nullable=True)
    introduction = Column(Text, nullable=True)
    biography = Column(Text, nullable=True)
    achievements = Column(Text, nullable=True)
    mission = Column(Text, nullable=True)
    github_link = Column(String, nullable=True)
    linkedin_link = Column(String, nullable=True)
    email = Column(String, nullable=True)
    website_link = Column(String, nullable=True)
    show_contact_button = Column(Boolean, default=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
