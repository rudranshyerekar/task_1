"""
SQLAlchemy models — re-export all models so Alembic autogenerate picks them up.

Import `Base` and all model classes from this package:
    from app.models import Base, HCP, Product, Interaction, InteractionAuditLog
"""

from app.core.database import Base  # noqa: F401

from app.models.hcp import HCP  # noqa: F401
from app.models.product import Product  # noqa: F401
from app.models.interaction import Interaction  # noqa: F401
from app.models.audit_log import InteractionAuditLog  # noqa: F401

__all__ = ["Base", "HCP", "Product", "Interaction", "InteractionAuditLog"]
