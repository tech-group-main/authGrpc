from sqlalchemy import String, ForeignKey, Boolean, Text, func, DateTime
from sqlalchemy.dialects.postgresql import INET
from sqlalchemy.orm import Mapped, mapped_column

from datetime import datetime

from src.database import Base
from src.utils.utils import datetime_now

class RefreshTokens(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, server_default=func.uuid_generate_v7())
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("auth_users.id"), nullable=False)
    user_agent: Mapped[String] = mapped_column(Text, nullable=True)
    ip_address: Mapped[INET] = mapped_column(String(45), nullable=True)
    revoked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime_now, onupdate=datetime_now)