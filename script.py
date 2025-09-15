import requests  # Library to send HTTP requests to the Polygon API
import os        # Used to access environment variables (like API keys)
import csv       # Used to write the output to a CSV file
import time      # Used to add delays between API calls (rate limiting)
from dotenv import load_dotenv  # Loads variables from a .env file (API keys, configs)

# --- Load Environment Variables ---
load_dotenv()  # Reads the .env file in the current directory and loads variables into the environment
POLYGON_API_KEY = os.getenv("POLYGON_API_KEY")  # Retrieves your Polygon API key from the environment

# --- Configuration ---
LIMIT = 25000  # Total number of ticker records you want to fetch (can be more than 1000)
PER_PAGE = 1000  # Polygon's maximum number of results per API call (do NOT exceed this)

# --- Prepare Variables ---
tickers = []  # This will hold all the ticker records we collect
# Build the initial API URL, requesting the first page with PER_PAGE results
url = f"https://api.polygon.io/v3/reference/tickers?market=stocks&active=true&order=asc&limit={PER_PAGE}&sort=ticker&apiKey={POLYGON_API_KEY}"

# --- Fetch Data in Pages ---
while len(tickers) < LIMIT:
    # Send a GET request to Polygon API
    response = requests.get(url)
    data = response.json()  # Parse the JSON response into a Python dictionary

    # If the response contains results, add them to our list
    if 'results' in data:
        tickers.extend(data['results'])  # Append all ticker records from this page

    # If there is a next page and we still need more data, update URL to fetch next batch
    if 'next_url' in data and len(tickers) < LIMIT:
        url = data['next_url'] + f"&apiKey={POLYGON_API_KEY}"  # Add API key to next_url
        time.sleep(12)  # Sleep for 12 seconds to respect Polygon's free tier rate limits
    else:
        break  # Stop if no more pages or we have enough data

# --- Post-Processing ---
# Trim the list in case we fetched slightly more than LIMIT due to pagination
tickers = tickers[:LIMIT]

# Print how many tickers we successfully retrieved
print(f"Retrieved {len(tickers)} tickers")

# --- Prepare CSV Writing ---
# Create a sample dictionary to extract fieldnames dynamically (avoids hardcoding column names)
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
fieldnames = list(example_ticker.keys())  # Extract column headers from example dictionary
output_csv = 'tickers.csv'  # Output filename

# --- Write Data to CSV ---
with open(output_csv, mode='w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)  # Create a CSV writer with column headers
    writer.writeheader()  # Write the header row first
    # Write each ticker's data as a row in the CSV
    for t in tickers:
        row = {key: t.get(key, '') for key in fieldnames}  # Safely extract each field, fallback to empty string if missing
        writer.writerow(row)

# Print confirmation message
print(f"Wrote {len(tickers)} records to {output_csv}")
