from datetime import datetime

def format_date(date_str):
    """Format date string for better display."""
    try:
        # Assuming date is in ISO format, adjust parsing as needed
        if isinstance(date_str, str):
            date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            return date_obj.strftime('%Y-%m-%d %H:%M')
        return str(date_str)
    except (ValueError, AttributeError):
        return str(date_str)