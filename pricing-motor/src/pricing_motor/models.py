from dataclasses import dataclass, field
from decimal import Decimal


@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str = "USD"

    def __post_init__(self) -> None:
        if not self.currency:
            raise ValueError("Currency must not be empty")


@dataclass(frozen=True)
class PricingContext:
    base_price: Money
    quantity: int = 1
    stock_level: int = 100
    customer_tier: str = "standard"

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("Quantity must be positive")


@dataclass(frozen=True)
class TraceStep:
    rule_id: str
    description: str
    before: Decimal
    after: Decimal


@dataclass(frozen=True)
class PriceResult:
    final_price: Money
    trace: list[TraceStep] = field(default_factory=list)