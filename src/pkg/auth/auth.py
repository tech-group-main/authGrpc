from datetime import datetime, timedelta
from jose import jwt, JWTError

from src.config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

def create_access_token(subject: str) -> str:
    print(ACCESS_TOKEN_EXPIRE_MINUTES)

    dt = datetime.utcnow()

    payload = {
        "sub": subject,
        "iat": dt,
        "exp": dt + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        "iss": "auth-service",
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def verify_access_token(token: str) -> str:
    try:
        payload = jwt.decode(
            token, 
            SECRET_KEY, 
            algorithms=[ALGORITHM],
            options={
                "require_exp": True,
            }
        )
        subject: str = payload.get("sub")
        if subject is None:
            raise ValueError("Invalid token: subject missing")
        return subject
    except JWTError as e:
        raise ValueError(f"Invalid token: {str(e)}")