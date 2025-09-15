import requests
import os
import csv
import time
from dotenv import load_dotenv

load_dotenv()
POLYGON_API_KEY = os.getenv("POLYGON_API_KEY")

LIMIT = 25000  
PER_PAGE = 1000  

tickers = []
url = f"https://api.polygon.io/v3/reference/tickers?market=stocks&active=true&order=asc&limit={PER_PAGE}&sort=ticker&apiKey={POLYGON_API_KEY}"

while len(tickers) < LIMIT:
    response = requests.get(url)
    data = response.json()

    if 'results' in data:
        tickers.extend(data['results'])

    if 'next_url' in data and len(tickers) < LIMIT:
        url = data['next_url'] + f"&apiKey={POLYGON_API_KEY}"
        time.sleep(12)  # Respect rate limits
    else:
        break

# Trim to requested LIMIT
tickers = tickers[:LIMIT]

print(f"Retrieved {len(tickers)} tickers")

# Write to CSV
example_ticker = {
    'ticker': 'AACIU',
    'name': 'Armada Acquisition Corp. II Units',
    'market': 'stocks',
    'locale': 'us',
    'primary_exchange': 'XNAS',
    'type': 'UNIT',
    'active': True,
    'currency_name': 'usd',
    'cik': '0002044009',
    'last_updated_utc': '2025-09-15T06:04:58.614754817Z'
}
fieldnames = list(example_ticker.keys())
output_csv = 'tickers.csv'

with open(output_csv, mode='w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for t in tickers:
        row = {key: t.get(key, '') for key in fieldnames}
        writer.writerow(row)

print(f"Wrote {len(tickers)} records to {output_csv}")
