# scripts/data_preprocess/data_get.py

import requests
import sys
from pathlib import Path

try:

    # URL and output file path from Snakemake object
    url = snakemake.params.url
    output_file = Path(snakemake.output.raw_csv)
    
    # pathlib library
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Requests library
    print(f"Downloading data from: {url}")
    response = requests.get(url)
    response.raise_for_status()
    
    # Python built-in 'open' function
    with open(output_file, "wb") as f:
        f.write(response.content)

    print(f"Successfully downloaded and saved to {output_file}")

except Exception as e:
    # sys library
    print(f"Error downloading data: {e}", file=sys.stderr)
    sys.exit(1)