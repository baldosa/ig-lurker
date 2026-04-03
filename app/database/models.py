from datetime import datetime
from typing import List, Optional
from sqlalchemy import UniqueConstraint, BigInteger, ForeignKey, Text, DateTime, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Thread(Base):
    __tablename__ = "threads"
    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[Optional[str]]
    last_archived_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    messages: Mapped[List["Message"]] = relationship(back_populates="thread")

class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(Text, primary_key=True)
    username: Mapped[str]
    full_name: Mapped[Optional[str]]
    messages: Mapped[List["Message"]] = relationship(back_populates="user")

class Message(Base):
    __tablename__ = "messages"
    id: Mapped[str] = mapped_column(primary_key=True)
    thread_id: Mapped[str] = mapped_column(ForeignKey("threads.id"))
    user_id: Mapped[str] = mapped_column(Text, ForeignKey("users.id"))
    reply_to_id: Mapped[Optional[str]] = mapped_column(
        ForeignKey('messages.id'), 
        nullable=True
    )
    timestamp: Mapped[datetime]
    text: Mapped[Optional[str]] = mapped_column(Text)
    item_type: Mapped[str] # 'text', 'clip', etc.
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSONB)
    
    thread: Mapped["Thread"] = relationship(back_populates="messages")
    user: Mapped["User"] = relationship(back_populates="messages")
    reactions: Mapped[List["Reaction"]] = relationship(cascade="all, delete-orphan")

class Reaction(Base):
    __tablename__ = "reactions"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    message_id: Mapped[str] = mapped_column(ForeignKey("messages.id"))
    user_id: Mapped[str] = mapped_column(Text, ForeignKey("users.id"))
    emoji: Mapped[str]

    __table_args__ = (
        UniqueConstraint('message_id', 'user_id', name='uix_message_user_reaction'),
    )
