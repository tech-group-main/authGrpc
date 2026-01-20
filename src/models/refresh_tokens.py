from sqlalchemy import String, ForeignKey, Boolean, Text, func, DateTime
from sqlalchemy.dialects.postgresql import INET
from sqlalchemy.orm import Mapped, mapped_column

from datetime import datetime
from sqlalchemy import Enum

from src.database import Base
from src.utils.utils import datetime_now

from src.models.auth_identities import AuthProvider

class RefreshToken(Base):
    __tablename__ = "refresh_token"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, server_default=func.uuid_generate_v7())
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("auth_users.id"), nullable=False)
    ip_address: Mapped[str] = mapped_column(INET, nullable=True)
    user_agent: Mapped[str] = mapped_column(Text, nullable=True)
    client_app: Mapped[str] = mapped_column(String(50), nullable=True)
    auth_provider: Mapped[AuthProvider] = mapped_column(Enum(AuthProvider), nullable=False)
    revoked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime_now, onupdate=datetime_now)