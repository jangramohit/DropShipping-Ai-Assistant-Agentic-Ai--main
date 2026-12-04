"""Public India search-interest signals. Not product sales or purchase-intent data."""
import hashlib
import threading
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from urllib.parse import urlencode
import httpx
from .store import now

URL = 'https://trends.google.com/trending/rss?geo=IN'
_cache = None
_cached_at = 0
_lock = threading.Lock()

def parse_feed(text):
    root = ET.fromstring(text)
    ns = {'ht': 'https://trends.google.com/trending/rss'}
    signals = []
    for item in root.findall('./channel/item')[:30]:
        title = (item.findtext('title') or '').strip()[:200]
        raw_date = item.findtext('pubDate') or ''
        try:
            date = parsedate_to_datetime(raw_date).astimezone(timezone.utc)
        except (ValueError, TypeError):
            continue
        age = datetime.now(timezone.utc) - date
        if not title or age > timedelta(days=7) or age < timedelta(hours=-1):
            continue
        signals.append(dict(id='trend-' + hashlib.sha256((title + raw_date).encode()).hexdigest()[:12],
                            title=title, published_at=date.isoformat(),
                            approximate_searches=item.findtext('ht:approx_traffic', namespaces=ns) or 'Not provided',
                            url='https://trends.google.com/trends/explore?' + urlencode({'geo': 'IN', 'q': title}),
                            source='Google Trends India', kind='search_interest'))
    return signals

def snapshot():
    global _cache, _cached_at
    with _lock:
        if _cache is not None and time.monotonic() - _cached_at < 600:
            return dict(_cache, cached=True)
        try:
            response = httpx.get(URL, timeout=12, follow_redirects=True)
            response.raise_for_status()
            if len(response.content) > 2_000_000:
                raise ValueError('Feed exceeds size limit')
            signals = parse_feed(response.text)
            result = dict(status='available' if signals else 'empty', fetched_at=now(), country='IN',
                          source_url=URL, signals=signals, cached=False,
                          note='Search interest is not product demand. Only relevant signals should inform product hypotheses.')
        except (httpx.HTTPError, ET.ParseError, ValueError):
            result = dict(status='unavailable', fetched_at=now(), country='IN', source_url=URL, signals=[], cached=False,
                          note='Live trend source is unavailable. Research can suggest hypotheses, but cannot confirm current trends.')
        _cache, _cached_at = result, time.monotonic()
        return result
