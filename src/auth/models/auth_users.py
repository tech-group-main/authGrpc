from sqlalchemy import String, func, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from datetime import datetime

from src.database import Base
from src.utils.utils import datetime_now

class AuthUsers(Base):
    __tablename__ = "auth_users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, server_default=func.uuid_generate_v7())
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime_now, onupdate=datetime_now)