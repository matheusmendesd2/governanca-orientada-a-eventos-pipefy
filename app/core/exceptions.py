from __future__ import annotations


class GovernanceError(Exception):
    """Base exception for all application errors."""

    def __init__(self, message: str, code: str = "INTERNAL_ERROR") -> None:
        self.message = message
        self.code = code
        super().__init__(self.message)


class NotFoundError(GovernanceError):
    def __init__(self, entity: str, identifier: str) -> None:
        super().__init__(
            message=f"{entity} not found: {identifier}",
            code="NOT_FOUND",
        )


class ValidationError(GovernanceError):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, code="VALIDATION_ERROR")


class VendorNotFoundError(NotFoundError):
    def __init__(self, document: str) -> None:
        super().__init__(entity="Vendor", identifier=document)
