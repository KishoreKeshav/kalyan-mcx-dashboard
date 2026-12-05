import csv
import io
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

URL = 'https://images.dhan.co/api-data/api-scrip-master-detailed.csv'
with urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'KalyanMCXContractDiscovery/1.0'}), timeout=45) as response:
    data = response.read().decode('utf-8-sig')
rows = csv.DictReader(io.StringIO(data))
today = datetime.now(ZoneInfo('Asia/Kolkata')).date()
contracts = []
for row in rows:
    if row.get('EXCH_ID', '').strip().upper() != 'MCX': continue
    if row.get('UNDERLYING_SYMBOL', '').strip().upper() != 'GOLD': continue
    if row.get('INSTRUMENT', '').strip().upper() != 'FUTCOM': continue
    if row.get('INSTRUMENT_TYPE', '').strip().upper() != 'FUTCOM': continue
    try: expiry = datetime.strptime(row['SM_EXPIRY_DATE'].strip()[:10], '%Y-%m-%d').date()
    except (ValueError, KeyError): continue
    if expiry < today: continue
    contracts.append({'expiry': expiry.isoformat(), 'securityId': row['SECURITY_ID'].strip(), 'symbol': row.get('DISPLAY_NAME', '').strip(), 'exchange': 'MCX', 'instrument': 'FUTCOM'})
contracts.sort(key=lambda x: (x['expiry'], x['securityId']))
unique = {}
for item in contracts: unique.setdefault(item['expiry'], item)
selected = list(unique.values())[:3]
if len(selected) < 3: raise RuntimeError(f'Only {len(selected)} active GOLD futures; refusing to overwrite previous data')
result = {'source': URL, 'generatedAtUTC': datetime.now(timezone.utc).isoformat(), 'priceStatus': 'unavailable', 'contracts': selected}
Path('mcx-contracts.json').write_text(json.dumps(result, indent=2) + '\n')
print('Selected contract expiries:', [c['expiry'] for c in selected])
