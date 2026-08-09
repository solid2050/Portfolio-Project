def validate_date_range(start, end):
    if start >= end:
        raise ValueError("start must be earlier than end")


def validate_positive_value(value, name="value"):
    if value <= 0:
        raise ValueError(f"{name} must be positive")
