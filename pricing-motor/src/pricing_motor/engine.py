from decimal import Decimal
from typing import Protocol

from pricing_motor.models import Money, PriceResult, PricingContext, TraceStep


class PricingRule(Protocol):
    rule_id: str
    description: str

    def apply(self, current_amount: Decimal, context: PricingContext) -> Decimal:
        ...


class LowStockSurchargeRule:
    rule_id = "low_stock_surcharge"
    description = "10% felár alacsony készlet esetén (készlet < 10)"

    def __init__(self, threshold: int = 10, surcharge_rate: Decimal = Decimal("0.10")) -> None:
        self.threshold = threshold
        self.surcharge_rate = surcharge_rate

    def apply(self, current_amount: Decimal, context: PricingContext) -> Decimal:
        if context.stock_level < self.threshold:
            return current_amount * (Decimal("1") + self.surcharge_rate)
        return current_amount


class PricingEngine:
    def __init__(self, rules: list[PricingRule] | None = None) -> None:
        self._rules = list(rules or [])

    def calculate(self, context: PricingContext) -> PriceResult:
        amount = context.base_price.amount
        trace: list[TraceStep] = []

        for rule in self._rules:
            updated = rule.apply(amount, context)
            if updated != amount:
                trace.append(
                    TraceStep(
                        rule_id=rule.rule_id,
                        description=rule.description,
                        before=amount,
                        after=updated,
                    )
                )
                amount = updated

        return PriceResult(
            final_price=Money(amount=amount, currency=context.base_price.currency),
            trace=trace,
        )