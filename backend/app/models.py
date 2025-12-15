from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .database import Base
import datetime
import uuid

class User(Base):
    __tablename__ = 'users'
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(64), unique=True, nullable=False)
    email = Column(String(255), unique=True)
    password_hash = Column(String(255))
    trainer_level = Column(Integer, default=1)
    current_xp = Column(Integer, default=0)
    xp_to_next_level = Column(Integer, default=1000)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    platform_links = relationship('PlatformLink', back_populates='user')

class PlatformLink(Base):
    __tablename__ = 'platform_links'
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey('users.id'))
    platform_type = Column(String(20), nullable=False)
    platform_id = Column(String(128), nullable=False)
    display_name = Column(String(128))
    last_checked_at = Column(DateTime)

    user = relationship('User', back_populates='platform_links')

class MMRHistory(Base):
    __tablename__ = 'mmr_history'
    id = Column(Integer, primary_key=True)
    user_id = Column(String, ForeignKey('users.id'), nullable=False)
    platform_link_id = Column(String, ForeignKey('platform_links.id'))
    playlist = Column(String(32), nullable=False)
    mmr = Column(Integer, nullable=False)
    mmr_raw = Column(JSON)
    fetched_at = Column(DateTime, default=datetime.datetime.utcnow)

class TrainingPack(Base):
    __tablename__ = 'training_packs'
    id = Column(Integer, primary_key=True)
    pack_code = Column(String(32), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    creator = Column(String(128))
    suggested_rank = Column(String(32))
    difficulty = Column(String(32))
    xp_reward = Column(Integer, default=50)
    video_link = Column(String(512))
    description = Column(Text)

class Tag(Base):
    __tablename__ = 'tags'
    id = Column(Integer, primary_key=True)
    name = Column(String(64), unique=True, nullable=False)

class TrainingPackTag(Base):
    __tablename__ = 'training_pack_tags'
    pack_id = Column(Integer, ForeignKey('training_packs.id'), primary_key=True)
    tag_id = Column(Integer, ForeignKey('tags.id'), primary_key=True)

class UserTrainingLog(Base):
    __tablename__ = 'user_training_logs'
    id = Column(Integer, primary_key=True)
    user_id = Column(String, ForeignKey('users.id'))
    pack_id = Column(Integer, ForeignKey('training_packs.id'))
    completed_at = Column(DateTime, default=datetime.datetime.utcnow)
    xp_gained = Column(Integer)

class MatchLog(Base):
    __tablename__ = 'match_logs'
    id = Column(Integer, primary_key=True)
    user_id = Column(String, ForeignKey('users.id'))
    platform_link_id = Column(String, ForeignKey('platform_links.id'))
    playlist = Column(String(32))
    result = Column(String(8))
    mmr_before = Column(Integer)
    mmr_after = Column(Integer)
    mmr_change = Column(Integer)
    diagnostic_tag = Column(String(128))
    diagnostic_notes = Column(Text)
    recommended_packs = Column(JSON)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
