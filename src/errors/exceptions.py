class HarnessError(Exception):
    """Base class for all harness exceptions."""


class ConfigurationError(HarnessError):
    """Raised when configuration is invalid."""


class ModelError(HarnessError):
    """Raised when the model operation fails."""


class ToolError(HarnessError):
    """Raised when a tool operation fails."""


class PolicyError(HarnessError):
    """Raised when an operation violates policy."""


class LifecycleError(HarnessError):
    """Raised when a lifecycle transition is invalid."""
