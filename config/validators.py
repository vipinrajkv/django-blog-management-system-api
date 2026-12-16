"""Reusable validators."""
from django.core.exceptions import ValidationError

MAX_IMAGE_SIZE_MB = 5


def validate_image_size(image):
    """Reject images larger than ``MAX_IMAGE_SIZE_MB``."""
    if image.size > MAX_IMAGE_SIZE_MB * 1024 * 1024:
        raise ValidationError(f"Image size must not exceed {MAX_IMAGE_SIZE_MB} MB.")
