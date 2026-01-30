"""
Database models using SQLAlchemy
"""
from sqlalchemy import Column, String, Integer, DateTime, Float, Boolean, Text, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

Base = declarative_base()


def generate_uuid():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    phone_number = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    preferences = relationship("UserPreference", back_populates="user", uselist=False)
    bookings = relationship("Booking", back_populates="user")
    conversations = relationship("Conversation", back_populates="user")


class UserPreference(Base):
    __tablename__ = "user_preferences"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), unique=True, nullable=False)
    
    # Preferences
    favorite_cuisines = Column(JSON, default=list)  # ["Italian", "Japanese"]
    dietary_restrictions = Column(JSON, default=list)  # ["vegetarian", "gluten-free"]
    price_preference = Column(String, nullable=True)  # "budget", "moderate", "upscale"
    preferred_neighborhoods = Column(JSON, default=list)
    occasion_preferences = Column(JSON, default=dict)  # {"romantic": ["dim lighting", "quiet"]}
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    user = relationship("User", back_populates="preferences")


class Restaurant(Base):
    __tablename__ = "restaurants"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    
    # Basic info
    name = Column(String, nullable=False, index=True)
    cuisine_type = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    
    # Location
    address = Column(String, nullable=True)
    city = Column(String, nullable=True, index=True)
    state = Column(String, nullable=True)
    zip_code = Column(String, nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    
    # Details
    phone_number = Column(String, nullable=True)
    website = Column(String, nullable=True)
    price_range = Column(String, nullable=True)  # $, $$, $$$, $$$$
    rating = Column(Float, nullable=True)
    review_count = Column(Integer, default=0)
    
    # External IDs
    yelp_id = Column(String, nullable=True, unique=True)
    google_place_id = Column(String, nullable=True, unique=True)
    
    # Additional data
    hours = Column(JSON, nullable=True)
    amenities = Column(JSON, default=list)  # ["outdoor seating", "reservations"]
    photos = Column(JSON, default=list)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    bookings = relationship("Booking", back_populates="restaurant")


class Booking(Base):
    __tablename__ = "bookings"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    restaurant_id = Column(String, ForeignKey("restaurants.id"), nullable=False)
    
    # Booking details
    booking_date = Column(DateTime, nullable=False, index=True)
    party_size = Column(Integer, nullable=False)
    status = Column(String, default="confirmed")  # confirmed, cancelled, completed
    
    # Optional details
    special_requests = Column(Text, nullable=True)
    occasion = Column(String, nullable=True)  # birthday, anniversary, business
    
    # Confirmation
    confirmation_code = Column(String, unique=True, nullable=True)
    confirmation_sent = Column(Boolean, default=False)
    
    # External booking ID (if using real API)
    external_booking_id = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="bookings")
    restaurant = relationship("Restaurant", back_populates="bookings")


class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    
    # Conversation data
    messages = Column(JSON, default=list)  # List of message objects
    context = Column(JSON, default=dict)  # Conversation context and state
    
    # Status
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    user = relationship("User", back_populates="conversations")
