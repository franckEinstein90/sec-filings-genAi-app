def truncate_text(text, max_length=50):
    """Truncate text to specified length with ellipsis if needed."""
    if not text or len(str(text)) <= max_length:
        return str(text) if text else ""
    return str(text)[:max_length] + "..."
