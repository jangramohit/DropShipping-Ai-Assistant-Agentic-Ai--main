"""LangGraph research pipeline; SQLite owns approval and purchase transitions."""
import hashlib
import json
import time
from decimal import Decimal
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from .catalog import product
from .groq_provider import generate, ResearchError
from .domain import ResearchOutput, margin, money
from .store import encode, event

class State(TypedDict, total=False):
    run: dict

class Engine:
    def __init__(self, mode='demo'):
        if mode not in ('demo', 'live', 'groq'):
            raise ValueError('MODEL_MODE must be demo or live')
        self.mode = 'live' if mode == 'groq' else mode
        graph = StateGraph(State)
        graph.add_node('research', self.research)
        graph.add_node('source', self.source)
        graph.add_node('propose', self.propose)
        graph.add_edge(START, 'research')
        graph.add_edge('research', 'source')
        graph.add_edge('source', 'propose')
        graph.add_edge('propose', END)
        self.graph = graph.compile()

    def research(self, state):
        run = state['run']
        p = product(run['input']['product_id'])
        if self.mode == 'live':
            output, meta = generate(ResearchOutput, {'product': p, 'constraints': run['input'], 'country': 'India', 'currency': 'INR'},
                'You research products for Indian ecommerce. Use only the supplied facts. Describe audience hypotheses, '
                'COD/RTO considerations and local-market validation. Never claim current trends, verified Indian origin, '
                'certifications or demand without evidence. Cite only supplied evidence IDs. Return JSON.')
            run['inference'] = meta
            if not set(output['evidence_ids']).issubset({e['id'] for e in p['evidence']}):
                raise ResearchError('Model returned unsupported evidence identifiers.')
        else:
            output = ResearchOutput(
                summary=f"{p['name']} is an India-market {p['category'].lower()} catalogue candidate. Compare exact variants and landed costs before an approval.",
                opportunity=f"Test the appeal of {p['facts'].lower()} with a small product-page experiment. Demand has not been measured.",
                risks=['Demand is unvalidated; no live sales data is available.',
                       'Supplier prices, stock, and delivery estimates are synthetic.',
                       'Verify manufacturing origin, COD/RTO losses and physical samples before launch.'],
                evidence_ids=[p['evidence'][0]['id']], listing_title=p['name'],
                listing_description=f"Meet {p['name']}. {p['facts']}. Available in {p['variant']}. Confirm specifications and shipping before a real launch.").model_dump()
        run['research'] = output
        run['product'] = p
        event(run, 'Research analyst', 'Product facts retrieved with evidence references. ' + ('Live model response.' if self.mode == 'live' else 'Deterministic demo response; no model call.'))
        return {'run': run}

    def source(self, state):
        run = state['run']
        if 'offers' not in run:
            p = run['product']
            cost = Decimal(p['cost'])
            run['offers'] = [
                dict(id='northstar', name='Delhi Supply Studio (demo)', cost=money(cost), shipping='80.00', days='5–8', stock=48, compatible=True, variant=p['variant'], revision=1),
                dict(id='atlas', name='Jaipur Trade House (demo)', cost=money(cost + 40), shipping='60.00', days='3–5', stock=32, compatible=True, variant=p['variant'], revision=1),
                dict(id='budget', name='Surat Value Hub (demo)', cost=money(max(Decimal('1'), cost - 100)), shipping='50.00', days='9–14', stock=80, compatible=False, variant='Different size / specification', revision=1),
            ]
        for offer in run['offers']:
            offer['margin'] = margin(run['input'], offer)
            reasons = []
            if not offer['compatible']: reasons.append('Variant does not match')
            if offer['stock'] < 1: reasons.append('Out of stock')
            if offer['margin'] is None: reasons.append('Missing cost information')
            elif not offer['margin']['eligible']: reasons.append('Outside your margin or cost limits')
            offer['reasons'] = reasons
            offer['eligible'] = not reasons
        event(run, 'Sourcing & margin tools', 'Three synthetic offers checked for variant compatibility, availability, and contribution margin.')
        return {'run': run}

    def propose(self, state):
        run = state['run']
        options = [o for o in run['offers'] if o['eligible']]
        run['version'] = run.get('version', 0) + 1
        if not options:
            run['status'] = 'NEEDS_REVIEW'
            run['proposal'] = None
            event(run, 'Human review needed', 'No supplier meets all constraints. Start a new run with revised assumptions.', 'warning')
        else:
            selected = min(options, key=lambda o: Decimal(o['margin']['landed']))
            payload = dict(product_id=run['input']['product_id'], offer_id=selected['id'],
                           variant=run['product']['variant'], landed=selected['margin']['landed'], revision=selected['revision'], quantity=1)
            run['proposal'] = dict(version=run['version'], action=payload,
                                   action_hash=hashlib.sha256(encode(payload).encode()).hexdigest(),
                                   expires_at=time.time() + 900,
                                   margin=selected['margin'], supplier=selected['name'])
            run['status'] = 'WAITING_APPROVAL'
            event(run, 'Approval requested', f"{selected['name']} has the lowest eligible landed cost: {run['product'].get('currency', 'USD')} {selected['margin']['landed']}. No order has been placed.", 'pending')
        return {'run': run}

    def execute(self, run):
        return self.graph.invoke({'run': run})['run']

    def replan(self, run):
        return self.propose(self.source({'run': run}))['run']
