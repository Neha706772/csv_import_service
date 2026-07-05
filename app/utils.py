
REQUIRED_COLUMNS = {"employee_id", "name", "email", "department", "salary"}


def validate_csv_columns(fieldnames) -> bool:
    """Returns True if the CSV header contains all required columns."""
    if fieldnames is None:
        return False
    return REQUIRED_COLUMNS.issubset(set(fieldnames))