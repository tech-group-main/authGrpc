from pydantic import BaseModel, ConfigDict
from datetime import datetime

class AuthIdentitieReturnScheme(BaseModel):
    id: str
    user_id: str
    provider: str
    provider_user_id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
