def coerce_number(value, default=None, to_type=float):
    """Safely coerce a value to a numeric type.

    Handles dict wrappers like {'value': ...}, strings with commas, and numeric types.
    Returns `default` on failure.
    """
    if value is None:
        return default
    try:
        if isinstance(value, dict) and 'value' in value:
            value = value['value']
        if isinstance(value, (int, float)):
            return to_type(value)
        if isinstance(value, str):
            v = value.replace(',', '')
            return to_type(float(v))
        return to_type(value)
    except Exception:
        return default
