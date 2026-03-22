class AppError(Exception):
    status_code = 400

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class RuntimeUnavailableError(AppError):
    status_code = 503


class ModelSelectionError(AppError):
    status_code = 409
