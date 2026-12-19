"""Текстові пояснення розрахунку українською мовою."""
from decimal import ROUND_HALF_UP, Decimal


def fmt(value: Decimal, places: int) -> str:
    """Число з фіксованою кількістю знаків і комою."""
    q = Decimal(1).scaleb(-places)
    return f"{value.quantize(q, rounding=ROUND_HALF_UP):f}".replace(".", ",")


def fmt_t(value: Decimal, places: int) -> str:
    """Число без зайвих нулів у дробовій частині."""
    s = fmt(value, places)
    if "," in s:
        s = s.rstrip("0").rstrip(",")
    return s


def plural(n: int, one: str, few: str, many: str) -> str:
    """Форма слова за числівником: 1 банка, 2 банки, 5 банок."""
    n10, n100 = n % 10, n % 100
    if n10 == 1 and n100 != 11:
        return one
    if 2 <= n10 <= 4 and not 12 <= n100 <= 14:
        return few
    return many


def explain_tile(area, factor, module, pieces, per_box, packs) -> str:
    return (f"N = ⌈{fmt(area, 2)}·{fmt(factor, 2)} / {fmt(module, 4)}⌉ = {pieces} шт.; "
            f"⌈{pieces} / {per_box}⌉ = {packs} кор.")


def explain_paint(wall_area, layers, q, factor, liters, can_l, cans) -> str:
    word = plural(cans, "банка", "банки", "банок")
    return (f"V = {fmt(wall_area, 2)}·{layers}·{fmt_t(q, 3)}·{fmt(factor, 2)} = {fmt_t(liters, 3)} л; "
            f"⌈{fmt_t(liters, 3)} / {fmt_t(can_l, 3)}⌉ = {cans} {word}")


def explain_wallpaper(width_sum, roll_width, strips, roll_len, strip_len, per_roll, rolls) -> str:
    return (f"n = ⌈{fmt_t(width_sum, 3)} / {fmt_t(roll_width, 3)}⌉ = {strips}; "
            f"m = ⌊{fmt_t(roll_len, 3)} / {fmt_t(strip_len, 3)}⌋ = {per_roll}; "
            f"R = ⌈{strips} / {per_roll}⌉ = {rolls}")


def explain_laminate(floor_area, factor, area, pack_area, packs) -> str:
    word = plural(packs, "упаковка", "упаковки", "упаковок")
    return (f"S = {fmt_t(floor_area, 2)}·{fmt(factor, 2)} = {fmt_t(area, 2)} м²; "
            f"⌈{fmt_t(area, 2)} / {fmt_t(pack_area, 2)}⌉ = {packs} {word}")
