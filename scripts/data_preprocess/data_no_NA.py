# scripts/data_preprocess/data_no_NA.py
# This script is called by the 'data_no_NA' rule.
# It filters out rows with NA values in the specified filter column.

import pandas as pd
import sys
from pathlib import Path

try:
    # File paths from Snakemake object
    input_file = snakemake.input.raw_csv
    
    # pathlib library
    output_file = Path(snakemake.output.filtered_csv)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Configuration parameters
    config = snakemake.config
    filter_column = config["data_preprocess"]["data_no_NA"]["filter_column"]
    
    # pandas library (Data Transformation)
    print(f"Loading data from: {input_file}")
    df = pd.read_csv(input_file)
    
    print(f"Filtering rows where '{filter_column}' is NA...")
    df_clean = df.dropna(subset=[filter_column])
    print(f"Original rows: {len(df)}, Cleaned rows: {len(df_clean)}, Removed: {len(df) - len(df_clean)}")
    
    # Save filtered data
    df_clean.to_csv(output_file, index=False)
    print(f"Successfully saved filtered data to: {output_file}")

except Exception as e:
    # sys library
    print(f"Error filtering data: {e}", file=sys.stderr)
    sys.exit(1)

