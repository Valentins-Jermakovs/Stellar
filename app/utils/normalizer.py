"""Utilities for normalizing user-provided data."""

from typing import Any

from pydantic import BaseModel


class DataNormalizer:
    """Normalize strings and Pydantic model data."""

    @staticmethod
    def normalize_string(value: str) -> str:
        """Remove leading and trailing whitespace."""

        return value.strip()

    @staticmethod
    def normalize_model(
        model: BaseModel,
        *,
        exclude_unset: bool = False,
    ) -> dict[str, Any]:
        """Extract model values and normalize string fields."""

        values = model.model_dump(exclude_unset=exclude_unset)

        return {
            field: value.strip() if isinstance(value, str) else value
            for field, value in values.items()
        }