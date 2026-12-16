from decimal import Decimal

from pricing_motor.engine import (
    LowStockSurchargeRule,
    MinPriceGuardrailRule,
    PricingEngine,
    QuantityDiscountRule,
)
from pricing_motor.models import Money, PricingContext


def test_combines_surcharge_discount_and_guardrail() -> None:
    engine = PricingEngine(
        rules=[
            LowStockSurchargeRule(threshold=10, surcharge_rate=Decimal("0.10")),
            QuantityDiscountRule(min_quantity=5, discount_rate=Decimal("0.20")),
            MinPriceGuardrailRule(floor_amount=Decimal("950")),
        ],
        quantum=Decimal("1"),
    )
    context = PricingContext(
        base_price=Money(amount=Decimal("1000"), currency="HUF"),
        quantity=6,
        stock_level=4,
    )

    result = engine.calculate(context)

    # 1000 -> +10% = 1100 -> -20% = 880 -> guardrail = 950
    assert result.final_price.amount == Decimal("950")
    assert [step.rule_id for step in result.trace] == [
        "low_stock_surcharge",
        "quantity_discount",
        "min_price_guardrail",
    ]