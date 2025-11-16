def validate_phone(phone: str) -> None:
    if len(phone) != 10:
        raise ValueError(f"Phone must be exactly 10 digits, got {len(phone)}: '{phone}'.")
    if not phone.isdigit():
        raise ValueError(f"Phone must contain only digits, got: '{phone}'.")