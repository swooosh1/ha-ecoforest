"""Exceptions for pyecoforest."""


class EcoforestError(Exception):
    """Base exception for pyecoforest."""


class EcoforestAuthenticationRequired(EcoforestError):
    """Authentication required exception."""


class EcoforestConnectionError(EcoforestError):
    """Connection error exception."""
