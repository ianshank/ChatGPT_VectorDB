class ChatvecError(Exception):
    """Base chatvec exception."""


class ExportLoadError(ChatvecError):
    """Raised when export cannot be safely loaded."""


class ExportFormatError(ChatvecError):
    """Raised when export format is unknown or invalid."""


class SecurityError(ChatvecError):
    """Raised on security policy violations."""
