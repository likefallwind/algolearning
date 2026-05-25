from __future__ import annotations


class _Metric:
    def __init__(self, name: str, documentation: str, labelnames: list[str] | None = None) -> None:
        self.name = name
        self.documentation = documentation
        self.labelnames = labelnames or []
        self.value = 0.0

    def labels(self, **kwargs: str) -> "_Metric":
        return self

    def inc(self, amount: float = 1.0) -> None:
        self.value += amount

    def set(self, value: float) -> None:
        self.value = value

    def observe(self, value: float) -> None:
        self.value = value


class Counter(_Metric):
    pass


class Gauge(_Metric):
    pass


class Histogram(_Metric):
    pass

