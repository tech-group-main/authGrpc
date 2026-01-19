from sqlalchemy import String, ForeignKey, func, DateTime
from sqlalchemy.orm import Mapped, mapped_column , relationship

from datetime import datetime
from enum import Enum

from src.database import Base
from src.utils.utils import datetime_now

class AuthProvider(str, Enum):
    TELEGRAM = "telegram"

class AuthIdentitie(Base):
    __tablename__ = "auth_identitie"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, server_default=func.uuid_generate_v7())
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("auth_users.id"), nullable=False)
    provider: Mapped[AuthProvider] = mapped_column(String(50), nullable=False)
    provider_user_id: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime_now, onupdate=datetime_now)