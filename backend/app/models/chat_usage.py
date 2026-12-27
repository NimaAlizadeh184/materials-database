from sqlalchemy import Column, Date, Integer

from app.database import Base


class ChatUsage(Base):
    """How many AI questions were asked each day, by everyone together."""

    __tablename__ = "chat_usage"

    day = Column(Date, primary_key=True)
    questions = Column(Integer, nullable=False)
