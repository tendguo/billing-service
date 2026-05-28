from fastapi import HTTPException, status


class BillingError(Exception):
    def __init__(self, message: str, code: str = "billing_error") -> None:
        self.message = message
        self.code = code
        super().__init__(message)


class NotFoundError(BillingError):
    pass


class ConflictError(BillingError):
    pass


class InsufficientBalanceError(BillingError):
    pass


class ValidationError(BillingError):
    pass


class PricingNotConfiguredError(BillingError):
    pass


def to_http_exception(error: BillingError) -> HTTPException:
    if isinstance(error, NotFoundError):
        status_code = status.HTTP_404_NOT_FOUND
    elif isinstance(error, InsufficientBalanceError):
        status_code = status.HTTP_409_CONFLICT
    elif isinstance(error, (ConflictError, PricingNotConfiguredError, ValidationError)):
        status_code = status.HTTP_400_BAD_REQUEST
    else:
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR

    return HTTPException(status_code=status_code, detail={"code": error.code, "message": error.message})
