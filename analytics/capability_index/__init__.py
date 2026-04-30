"""AI capability index module.

Combines benchmark, adoption, and expert assessments into the composite κ
per pre-registration §3.
"""

from .compose import compose_capability
from .validators import CapabilityValidationError, validate_capability_components

__all__ = [
    "CapabilityValidationError",
    "compose_capability",
    "validate_capability_components",
]
