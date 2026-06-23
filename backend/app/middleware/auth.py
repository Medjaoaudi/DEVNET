from functools import wraps

import jwt
from flask import current_app, g, request

from app.exceptions import ForbiddenError, UnauthorizedError


def token_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise UnauthorizedError("Acces refuse. Token manquant.")

        token = auth_header.split(" ", 1)[1]
        try:
            g.user = jwt.decode(
                token,
                current_app.config["JWT_SECRET"],
                algorithms=["HS256"],
            )
        except jwt.PyJWTError:
            raise UnauthorizedError("Token invalide ou expire.")

        return view(*args, **kwargs)

    return wrapper


def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            user = getattr(g, "user", None)
            if not user or user.get("role") not in roles:
                raise ForbiddenError()
            return view(*args, **kwargs)

        return wrapper

    return decorator
