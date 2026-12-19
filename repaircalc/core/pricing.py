"""Вартість позицій і підсумок."""


def item_cost(packs: int, price_kop: int | None) -> int | None:
    """Вартість позиції в копійках або None, якщо ціну не задано."""
    return None if price_kop is None else packs * price_kop


def total_cost(costs: list[int | None]) -> tuple[int, bool]:
    """Сума відомих вартостей і ознака повноти цін."""
    known = [c for c in costs if c is not None]
    return sum(known), len(known) == len(costs)
