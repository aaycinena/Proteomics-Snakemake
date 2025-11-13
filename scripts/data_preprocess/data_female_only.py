# scripts/data_preprocess/data_female_only.py
# This script is called by the 'data_female_only' rule.
# It retains rows matching the configured sex category.

import pandas as pd
import sys
from pathlib import Path

try:
    input_file = snakemake.input.filtered_csv
    output_file = Path(snakemake.output.female_csv)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    config = snakemake.config
    target_sex = config["data_preprocess"]["data_female_only"]["target_sex"]

    print(f"Loading NA-filtered dataset from: {input_file}")
    df = pd.read_csv(input_file)

    print(f"Filtering rows where 'sex' equals '{target_sex}'...")
    df_female = df[df["sex"] == target_sex]
    print(f"Input rows: {len(df)}, Female-only rows: {len(df_female)}, Removed: {len(df) - len(df_female)}")

    df_female.to_csv(output_file, index=False)
    print(f"Successfully saved female-only dataset to: {output_file}")

except Exception as e:
    print(f"Error while generating female-only dataset: {e}", file=sys.stderr)
    sys.exit(1)

