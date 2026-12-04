from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, model_validator
from . import groq_provider, trends
from .catalog import PRODUCTS
from .store import now

class DiscoveryInput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    query: str = Field(min_length=3, max_length=300)
    audience: str = Field(default='Young adults and first-time online buyers', min_length=3, max_length=200)
    region: Literal['All India', 'Metro cities', 'Tier 2 & 3 cities', 'North India', 'South India', 'West India', 'East India'] = 'All India'
    language: Literal['English', 'Hindi', 'Hinglish'] = 'English'
    max_price: Decimal = Field(default=Decimal('2000'), ge=100, le=100000, decimal_places=2)

class Idea(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    category: str = Field(max_length=80)
    rationale: str = Field(max_length=1500)
    audience: str = Field(max_length=400)
    trend_assessment: str = Field(max_length=1000)
    evidence_ids: list[str] = Field(max_length=10)
    price_low: Decimal = Field(ge=1, le=100000)
    price_high: Decimal = Field(ge=1, le=100000)
    seasonality: str = Field(max_length=500)
    sourcing_direction: str = Field(max_length=700)
    risks: list[str] = Field(min_length=1, max_length=5)
    validation_steps: list[str] = Field(min_length=2, max_length=5)
    @model_validator(mode='after')
    def ordered_prices(self):
        if self.price_low > self.price_high:
            raise ValueError('Price range is reversed')
        return self

class DiscoveryOutput(BaseModel):
    summary: str = Field(max_length=2000)
    market_caveat: str = Field(max_length=1200)
    ideas: list[Idea] = Field(min_length=3, max_length=6)

INSTRUCTION = '''You are an India-first ecommerce product research analyst. Analyze the supplied niche, audience, region and current public search-interest signals. Suggest 3–6 specific physical-product opportunities.
All prices are INR price-testing hypotheses, never supplier quotes. Price ranges must not exceed the user's max_price.
Never invent sales volume, search growth percentages, popularity scores, supplier verification, or Made in India provenance.
Google Trends signals often concern news, entertainment or sport. Do not force unrelated product connections. No relevant evidence means an explicitly unvalidated hypothesis with empty evidence_ids.
Cite only supplied signal IDs when directly relevant; explain that search attention is not buying intent. Never claim a product is trending solely because you suggest it.
Consider Indian purchasing contexts, COD/RTO costs, regional relevance, seasonality, and local sourcing paths as suggestions. Do not invent legal/tax rates or festival dates. Do not make regulated medical claims.
Respond in the requested language while retaining the JSON field names. Include concrete validation steps and origin-verification guidance.'''

def research(report, mode):
    inputs = report['input']
    if mode != 'demo' and not groq_provider.configured():
        raise groq_provider.ResearchError('Add GROQ_API_KEY to backend/.env and restart the backend to enable Groq research.')
    sources = trends.snapshot()
    if mode == 'demo':
        output = dict(summary='Sample report layout only. These fixed ideas do not analyze your query. Enable Groq for personalized research.',
                      market_caveat='Demo samples are unvalidated. No current product demand or Indian manufacturing origin is established.', ideas=[])
        # Explicit fixtures, never presented as tailored inference or current trends.
        for p in PRODUCTS[:3]:
            price = min(Decimal(p['price']), Decimal(inputs['max_price']))
            output['ideas'].append(dict(name=p['name'], category=p['category'], rationale='Sample product idea for exploring the research format.',
                audience='Sample Indian online shopper segment; validate with interviews.', trend_assessment='Unvalidated sample; no current trend claim.', evidence_ids=[],
                price_low=str(max(Decimal('1'), price * Decimal('0.8'))), price_high=str(price),
                seasonality='Validate seasonal demand with historical product-specific searches.',
                sourcing_direction='Request samples and manufacturing-origin documentation from domestic suppliers.',
                risks=['No product-specific demand evidence.', 'Shipping, COD and RTO costs need validation.'],
                validation_steps=['Compare product-specific searches in India over 90 days.', 'Interview five target buyers and obtain two supplier quotes.']))
        output = DiscoveryOutput.model_validate(output).model_dump(mode='json')
        meta = dict(provider='Sample fixtures', model=None, usage=None)
    else:
        output, meta = groq_provider.generate(DiscoveryOutput, dict(brief=inputs, date=now(), country='India', currency='INR',
            source_status=sources['status'], search_signals=sources['signals']), INSTRUCTION)
    allowed = {s['id'] for s in sources['signals']}
    for idea in output['ideas']:
        if not set(idea['evidence_ids']).issubset(allowed):
            raise groq_provider.ResearchError('The model cited an unknown source. Research was rejected; please retry.')
        if Decimal(idea['price_high']) > Decimal(inputs['max_price']):
            raise groq_provider.ResearchError('The model exceeded your retail budget. Please retry.')
        idea['evidence_status'] = 'Search-signal hypothesis' if idea['evidence_ids'] else 'Unvalidated hypothesis'
        idea['origin_status'] = 'Manufacturing origin not verified'
    return dict(report, status='SUCCEEDED', completed_at=now(), result=output, sources=sources, inference=meta)
