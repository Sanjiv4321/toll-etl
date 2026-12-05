def to_number(value):
    value = value.replace(",", "").strip()
    try:
        return float(value)
    except ValueError:
        return None