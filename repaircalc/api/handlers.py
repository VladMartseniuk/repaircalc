"""Перетворення помилок на JSON {"error": {code, field, message}} з повідомленнями українською."""
import re

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from ..core.errors import DomainError
from .schemas import FIELD_RANGES, KINDS, RANGES


def build_path(loc) -> str:
    parts: list[str] = []
    prev_was_index = False
    for el in loc:
        if isinstance(el, int):
            if parts:
                parts[-1] = f"{parts[-1]}[{el}]"
            else:
                parts.append(f"[{el}]")
            prev_was_index = True
            continue
        if el in ("body", "query", "path"):
            continue
        if prev_was_index and el in KINDS:  # службова позначка дискримінатора
            prev_was_index = False
            continue
        prev_was_index = False
        parts.append(str(el))
    return ".".join(parts)


def _range_info(path: str):
    norm = re.sub(r"\[\d+\]", "[]", path)
    if norm in RANGES:
        return RANGES[norm]
    return FIELD_RANGES.get(norm.split(".")[-1])


def _shown(value) -> str:
    return str(value).replace(".", ",")


def message_for(err: dict, path: str) -> str:
    kind = err["type"]
    ctx = err.get("ctx", {})
    if kind in ("greater_than_equal", "less_than_equal", "greater_than", "less_than"):
        info = _range_info(path)
        if info:
            label, lo, hi, unit = info
            unit_text = f" {unit}" if unit else ""
            return f"{label} має бути в межах {lo} … {hi}{unit_text}, отримано {_shown(err.get('input'))}"
        return f"Значення поля {path} поза допустимим діапазоном"
    if kind == "missing":
        return f"Поле {path} обов'язкове"
    if kind in ("decimal_parsing", "decimal_type", "int_parsing", "int_type", "int_from_float", "float_parsing"):
        return f"Поле {path} має бути числом"
    if kind == "literal_error":
        return f"Недопустиме значення поля {path}; допустимі: {ctx.get('expected', '')}"
    if kind in ("union_tag_invalid", "union_tag_not_found"):
        return "Невідомий або відсутній тип матеріалу; допустимі: " + ", ".join(KINDS)
    if kind == "too_short":
        return "Потрібна хоча б одна позиція в items"
    if kind == "too_long":
        return f"Забагато елементів у полі {path} (не більше {ctx.get('max_length')})"
    if kind == "extra_forbidden":
        return f"Невідоме поле {path}"
    if kind == "value_error":
        return str(ctx.get("error", err["msg"]))
    if kind == "json_invalid":
        return "Некоректний JSON у тілі запиту"
    return str(err["msg"])


async def validation_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    err = exc.errors()[0]
    path = build_path(err["loc"])
    field = path if path and not path.startswith("[") else None
    body = {"error": {"code": "VALIDATION_ERROR", "field": field, "message": message_for(err, path)}}
    return JSONResponse(status_code=422, content=body)


async def domain_handler(_: Request, exc: DomainError) -> JSONResponse:
    return JSONResponse(status_code=exc.status, content=exc.to_dict())
