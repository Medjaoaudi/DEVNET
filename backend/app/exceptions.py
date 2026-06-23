class AppError(Exception):
    """Base application error with HTTP status code."""

    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class ValidationError(AppError):
    def __init__(self, message: str):
        super().__init__(message, 400)


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Acces refuse. Token manquant."):
        super().__init__(message, 401)


class ForbiddenError(AppError):
    def __init__(self, message: str = "Action non autorisee pour ce role."):
        super().__init__(message, 403)


class NotFoundError(AppError):
    def __init__(self, message: str):
        super().__init__(message, 404)
