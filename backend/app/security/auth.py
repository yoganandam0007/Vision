from fastapi import Header, HTTPException
from typing import Optional

DEFAULT_USER_ID = "user_default_dev"
DEFAULT_USER_NAME = "Lead Developer"
DEFAULT_USER_EMAIL = "developer@vision.local"

class CurrentUser:
    def __init__(self, user_id: str, name: str = DEFAULT_USER_NAME, email: str = DEFAULT_USER_EMAIL):
        self.user_id = user_id
        self.name = name
        self.email = email

async def get_current_user(x_user_id: Optional[str] = Header(None)) -> CurrentUser:
    """Extracts or defaults the current authenticated user for tenant isolation."""
    user_id = x_user_id.strip() if x_user_id and x_user_id.strip() else DEFAULT_USER_ID
    # Basic validation against path/injection characters
    if not user_id.replace("_", "").replace("-", "").isalnum():
        raise HTTPException(status_code=400, detail="Invalid user identifier")
    return CurrentUser(user_id=user_id)
