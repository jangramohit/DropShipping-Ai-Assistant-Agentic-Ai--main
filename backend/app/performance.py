"""Manual campaign measurements with deterministic, transparent economics."""
from datetime import date
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

class Measurement(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    name: str = Field(min_length=3, max_length=150)
    platform: Literal['Instagram', 'Facebook', 'YouTube Shorts']
    start_date: date
    end_date: date
    spend: Decimal = Field(ge=0, le=10000000, decimal_places=2)
    clicks: int = Field(ge=0, le=100000000, strict=True)
    orders: int = Field(ge=0, le=10000000, strict=True)
    returns: int = Field(ge=0, le=10000000, strict=True)
    price: Decimal = Field(gt=0, le=100000, decimal_places=2)
    cost: Decimal = Field(ge=0, le=100000, decimal_places=2)
    return_loss: Decimal = Field(ge=0, le=10000000, decimal_places=2)

    @model_validator(mode='after')
    def consistent(self):
        if self.end_date < self.start_date:
            raise ValueError('End date must follow start date')
        if self.returns > self.orders:
            raise ValueError('Returned orders cannot exceed orders')
        return self

def calculate(data):
    m = Measurement.model_validate(data)
    retained = m.orders - m.returns
    revenue = retained * m.price
    contribution = retained * (m.price - m.cost) - m.return_loss
    net = contribution - m.spend
    def rounded(value):
        return str(value.quantize(Decimal('0.01'))) if value is not None else None
    if retained == 0:
        status, insight = 'No retained orders', 'Check conversion tracking, the offer and returns before increasing spend.'
    elif contribution <= 0:
        status, insight = 'Review economics', 'The offer has no contribution available for advertising. Review pricing, costs and returns.'
    elif net < 0:
        status, insight = 'Below break-even', 'Ad spend exceeds measured contribution. Review the creative and offer before expanding.'
    else:
        status, insight = 'Above break-even' if net > 0 else 'At break-even', 'Verify attribution and repeat the result across settled periods before considering a larger test.'
    return dict(retained_orders=retained, revenue=rounded(revenue), contribution=rounded(contribution),
                net_contribution=rounded(net), cac=rounded(m.spend/retained if retained else None),
                break_even_cac=rounded(max(Decimal(0), contribution/retained) if retained else None),
                roas=rounded(revenue/m.spend if m.spend else None),
                cpc=rounded(m.spend/m.clicks if m.clicks else None), status=status, insight=insight)
