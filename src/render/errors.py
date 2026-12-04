class AppError(Exception):
    """base class for all application errors, always catch in the main"""


class ConfigError(AppError):
    """only raised when the config file is missgin or invalid"""
