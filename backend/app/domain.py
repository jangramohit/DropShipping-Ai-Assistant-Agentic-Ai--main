from decimal import Decimal, ROUND_HALF_UP
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict

Money = Decimal

def money(value):
    return str(Decimal(str(value)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

class RunInput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    product_id: str
    sale_price: Decimal = Field(gt=0, le=10000, max_digits=9, decimal_places=2, allow_inf_nan=False)
    ad_cost: Decimal = Field(default=Decimal('200'), ge=0, le=10000, max_digits=9, decimal_places=2)
    payment_fee: Decimal = Field(default=Decimal('45'), ge=0, le=10000, max_digits=9, decimal_places=2)
    loss_reserve: Decimal = Field(default=Decimal('100'), ge=0, le=10000, max_digits=9, decimal_places=2)
    min_margin: Decimal = Field(default=Decimal('0.15'), ge=0, le=1, allow_inf_nan=False)
    max_landed_cost: Decimal = Field(default=Decimal('2000'), gt=0, le=10000, decimal_places=2)

class Decision(BaseModel):
    version: int = Field(ge=1)
    action_hash: str
    decision: Literal['approve', 'reject']

class Scenario(BaseModel):
    event_id: str = Field(min_length=1, max_length=100)
    kind: Literal['stockout', 'price_increase', 'delay', 'delivered']

class ResearchOutput(BaseModel):
    summary: str = Field(max_length=2000)
    opportunity: str = Field(max_length=1000)
    risks: list[str] = Field(min_length=1, max_length=5)
    evidence_ids: list[str] = Field(min_length=1, max_length=12)
    listing_title: str = Field(max_length=160)
    listing_description: str = Field(max_length=3000)


def margin(inputs, offer):
    if offer.get('cost') is None or offer.get('shipping') is None:
        return None
    landed = Decimal(offer['cost']) + Decimal(offer['shipping'])
    before = Decimal(inputs['sale_price']) - landed - Decimal(inputs['payment_fee']) - Decimal(inputs['loss_reserve'])
    after = before - Decimal(inputs['ad_cost'])
    return dict(landed=money(landed), before_ads=money(before), contribution=money(after),
                rate=str(after / Decimal(inputs['sale_price'])),
                eligible=(after / Decimal(inputs['sale_price']) >= Decimal(inputs['min_margin'])
                          and landed <= Decimal(inputs['max_landed_cost'])))
