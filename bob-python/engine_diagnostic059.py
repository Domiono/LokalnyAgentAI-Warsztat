"""Bounded local startup diagnostic. Never copy raw server output to the chat."""
LIMIT=16384
RAM="Brakuje pamięci na uruchomienie. Zwolnij RAM lub wybierz mniejszy model."
CORRUPT="Nie rozpoznałem formatu wag. Sprawdź kompletność pobranego pliku GGUF."
CONFLICT="Port lokalny jest zajęty. Spróbuj włączyć model ponownie."
GENERIC="Sprawdź model, pamięć i zgodność silnika."


def hint(path):
    try:
        if path.is_symlink() or not path.is_file():
            return GENERIC
        with path.open("rb") as stream:
            size=stream.seek(0,2)
            stream.seek(max(0,size-LIMIT))
            text=stream.read(LIMIT).decode("utf-8","replace").lower()
        if "address already in use" in text or "eaddrinuse" in text:
            return CONFLICT
        if any(s in text for s in ("out of memory","failed to allocate","cannot allocate memory","std::bad_alloc")):
            return RAM
        if any(s in text for s in ("invalid magic","unexpected end of file","invalid gguf")):
            return CORRUPT
    except OSError:
        pass
    return GENERIC
