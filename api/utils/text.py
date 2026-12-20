import unicodedata


def fold(text: str) -> str:
    """Lowercase and strip accents, so "Carrée" and "carree" compare equal.

    NFD splits "é" into "e" + a separate accent mark; dropping the marks
    (category "Mn") leaves plain letters. casefold() is a stronger lower()
    that also handles letters like German "ß" -> "ss".
    """
    decomposed = unicodedata.normalize("NFD", text)
    without_accents = "".join(c for c in decomposed if unicodedata.category(c) != "Mn")
    return without_accents.casefold()
