from decimal import ROUND_HALF_UP, Decimal
from typing import Protocol

from pricing_motor.models import Money, PriceResult, PricingContext, TraceStep


class PricingRule(Protocol):
    rule_id: str
    description: str

    def apply(self, current_amount: Decimal, context: PricingContext) -> Decimal:
        ...


class LowStockSurchargeRule:
    rule_id = "low_stock_surcharge"
    description = "Apply a surcharge when stock is below threshold"

    def __init__(self, threshold: int = 10, surcharge_rate: Decimal = Decimal("0.10")) -> None:
        self.threshold = threshold
        self.surcharge_rate = surcharge_rate

    def apply(self, current_amount: Decimal, context: PricingContext) -> Decimal:
        if context.stock_level < self.threshold:
            return current_amount * (Decimal("1") + self.surcharge_rate)
        return current_amount


class QuantityDiscountRule:
    rule_id = "quantity_discount"
    description = "Apply a discount when quantity meets minimum threshold"

    def __init__(self, min_quantity: int = 5, discount_rate: Decimal = Decimal("0.05")) -> None:
        self.min_quantity = min_quantity
        self.discount_rate = discount_rate

    def apply(self, current_amount: Decimal, context: PricingContext) -> Decimal:
        if context.quantity >= self.min_quantity:
            return current_amount * (Decimal("1") - self.discount_rate)
        return current_amount


class MinPriceGuardrailRule:
    rule_id = "min_price_guardrail"
    description = "Clamp price so it does not drop below a minimum floor"

    def __init__(self, floor_amount: Decimal) -> None:
        self.floor_amount = floor_amount

    def apply(self, current_amount: Decimal, context: PricingContext) -> Decimal:
        if current_amount < self.floor_amount:
            return self.floor_amount
        return current_amount


class PricingEngine:
    def __init__(
        self,
        rules: list[PricingRule] | None = None,
        quantum: Decimal = Decimal("0.01"),
        rounding: str = ROUND_HALF_UP,
    ) -> None:
        self._rules = list(rules or [])
        self._quantum = quantum
        self._rounding = rounding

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

        # Round once at the end to keep intermediate rule calculations exact.
        rounded = amount.quantize(self._quantum, rounding=self._rounding)
        return PriceResult(
            final_price=Money(amount=rounded, currency=context.base_price.currency),
            trace=trace,
        )