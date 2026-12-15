from decimal import Decimal

from pricing_motor.engine import LowStockSurchargeRule, PricingEngine
from pricing_motor.models import Money, PricingContext


def test_applies_low_stock_surcharge_with_trace() -> None:
    engine = PricingEngine(
        rules=[LowStockSurchargeRule(threshold=10, surcharge_rate=Decimal("0.10"))]
    )
    context = PricingContext(
        base_price=Money(amount=Decimal("1000"), currency="HUF"),
        stock_level=4,
    )

    result = engine.calculate(context)

    assert result.final_price.amount == Decimal("1100.00")
    assert len(result.trace) == 1
    assert result.trace[0].rule_id == "low_stock_surcharge"