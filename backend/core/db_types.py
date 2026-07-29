"""
Cross-database GUID column type.

MySQL has no native UUID column type (unlike PostgreSQL's UUID). We store
UUIDs as CHAR(36) and let this TypeDecorator handle conversion to/from
Python's `uuid.UUID`, so model code (`Mapped[uuid.UUID]`) never has to know
or care what the underlying column actually is.
"""
import uuid

from sqlalchemy.types import CHAR, TypeDecorator


class GUID(TypeDecorator):
    """Stores a uuid.UUID as a CHAR(36) string; returns uuid.UUID on read."""

    impl = CHAR(36)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        if isinstance(value, uuid.UUID):
            return str(value)
        return str(uuid.UUID(str(value)))

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(value)
