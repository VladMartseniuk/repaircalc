"""Доменні помилки підсистеми розрахунку (таблиця 5 у ЛР4)."""


class DomainError(Exception):
    """Помилка з машинним кодом, назвою поля та повідомленням українською."""

    def __init__(self, code: str, message: str, field: str | None = None, status: int = 422):
        super().__init__(message)
        self.code = code
        self.message = message
        self.field = field
        self.status = status

    def to_dict(self) -> dict:
        return {"error": {"code": self.code, "field": self.field, "message": self.message}}
