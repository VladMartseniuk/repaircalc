"""Допоміжні числові функції: округлення вгору/вниз у Decimal."""
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal


def ceil_div(numerator: Decimal, denominator: Decimal) -> int:
    """⌈ numerator / denominator ⌉ без двійкових похибок."""
    return int((numerator / denominator).to_integral_value(ROUND_CEILING))


def floor_div(numerator: Decimal, denominator: Decimal) -> int:
    """⌊ numerator / denominator ⌋."""
    return int((numerator / denominator).to_integral_value(ROUND_FLOOR))
