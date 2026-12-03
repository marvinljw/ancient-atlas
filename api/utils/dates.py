def century_of(year: int) -> int:
    """80 -> 1, 1163 -> 12, -16 (16 BC) -> -1 (1st century BC)."""
    if year > 0:
        return (year - 1) // 100 + 1
    return -((-year - 1) // 100 + 1)
