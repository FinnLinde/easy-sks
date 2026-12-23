"""Domain errors that the API layer translates into HTTP responses."""

from __future__ import annotations


class DomainError(Exception):
    """A request violates a domain rule."""


class NotFoundError(DomainError):
    """A requested domain object does not exist."""
