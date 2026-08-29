"""Composable image preprocessing operations."""

__all__ = ["preprocess_image"]


def __getattr__(name: str):
    """Lazily expose the pipeline without preloading the CLI module."""
    if name == "preprocess_image":
        from .pipeline import preprocess_image

        return preprocess_image
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
