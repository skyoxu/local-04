"""Visual references always require visual evidence (ADR-0033)."""
from ..contracts import require


def validate(entry):
    require(entry.get("visual_verification_required"), "visual_verification_required must be true")
