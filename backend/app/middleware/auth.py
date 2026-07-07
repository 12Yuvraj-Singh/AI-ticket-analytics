from fastapi import Header, HTTPException, Depends
from typing import Dict, Any, List
from ..utils.jwt_helper import verify_jwt_token

def get_current_user(authorization: str = Header(None)) -> Dict[str, Any]:
    """
    FastAPI dependency to validate JWT authorization and return user payload.
    """
    if not authorization:
        # Default mock guest user if auth header is absent (to allow public frontend demo)
        return {"email": "guest@enterprise.com", "role": "Admin", "company": "Global Corp"}

    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header format. Use Bearer <token>")

    token = authorization.split(" ")[1]
    payload = verify_jwt_token(token)
    
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired JWT token")
        
    return payload

class RoleChecker:
    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: Dict[str, Any] = Depends(get_current_user)):
        role = current_user.get("role", "Customer")
        if role not in self.allowed_roles:
            raise HTTPException(
                status_code=403, 
                detail=f"Access forbidden. Required role(s): {self.allowed_roles}. Current role: {role}"
            )
        return current_user
