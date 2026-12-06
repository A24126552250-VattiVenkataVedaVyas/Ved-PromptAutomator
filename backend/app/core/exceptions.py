"""Domain exceptions. Messages are safe to show to API clients."""


class PromptGuardError(Exception):
    """Base exception for expected application failures."""


class InputRejectedError(PromptGuardError):
    """Raised when user-provided input fails validation or security checks."""


class ModelConfigurationError(PromptGuardError):
    """Raised when model credentials or configuration are invalid."""


class ModelExecutionError(PromptGuardError):
    """Raised when the model pipeline cannot produce a valid result."""


class ModelTimeoutError(ModelExecutionError):
    """Raised when the model pipeline exceeds the overall time budget."""
