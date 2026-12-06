"""JWT authentication and role-based authorization for FastAPI."""

from collections.abc import Callable

import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .jwt import JWTManager


class JWTAuth:
    """Provide JWT authentication and role-based authorization."""

    def __init__(self, jwt_manager: JWTManager):
        self.jwt_manager = jwt_manager

    async def get_current_user(
        self,
        credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
    ) -> dict:
        """Validate the access token and return its payload."""

        try:
            return self.jwt_manager.validate_access_token(
                credentials.credentials
            )

        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired",
            )

        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token",
            )

    def require_roles(self, roles: list[str]) -> Callable:
        """Create a dependency that requires specific user roles."""

        async def dependency(
            payload: dict = Depends(self.get_current_user),
        ) -> dict:
            """Verify that the authenticated user has a required role."""

            user_roles = payload.get("roles", [])

            if not any(role in user_roles for role in roles):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Forbidden",
                )

            return payload

        return dependency