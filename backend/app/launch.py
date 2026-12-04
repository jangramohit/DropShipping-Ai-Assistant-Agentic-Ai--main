"""Launch checklists: explicit progress, notes, and relative deadlines."""
from datetime import date, timedelta
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class LaunchInput(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    product: str = Field(min_length=3, max_length=150)
    launch_date: date

class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    status: Literal['todo','done','blocked']
    notes: str = Field(default='', max_length=2000)

TEMPLATE = [
 ('sample','Sourcing','Inspect a supplier sample',14,'Check dimensions, materials and quality against the product claims.'),
 ('supplier','Sourcing','Confirm supply and dispatch terms',12,'Record supplier contact, stock availability, lead time and replacement arrangements.'),
 ('photos','Storefront','Prepare original product photos',9,'Capture the product in use, its scale, details and packaging.'),
 ('page','Storefront','Finish the product page',7,'Confirm variants, INR pricing, dimensions and supported product claims.'),
 ('shipping','Fulfilment','Check serviceable PIN codes',6,'Verify delivery coverage, shipping charges and expected timelines with your fulfilment partner.'),
 ('returns','Fulfilment','Prepare your returns process',5,'Publish a clear returns process and establish who handles support and returned stock.'),
 ('checkout','Storefront','Test mobile checkout',3,'Place a test order and verify payment, address entry, confirmation and order receipt.'),
 ('pack','Fulfilment','Run a fulfilment rehearsal',2,'Pack a sample order, check tracking and confirm the customer support contact.'),
 ('review','Launch','Complete the launch review',0,'Review unresolved blockers, inventory, product page and campaign drafts before going live.'),
]

def tasks(payload):
    return [dict(id=key,category=category,title=title,due_date=(payload.launch_date-timedelta(days=offset)).isoformat(),
                 detail=detail,status='todo',notes='') for key,category,title,offset,detail in TEMPLATE]
