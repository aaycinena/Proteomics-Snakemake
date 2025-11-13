# scripts/data_stats/data_stats_descriptive_csv.py
# This script is called by the 'data_stats_descriptive_csv' rule.
# It loads the filtered penguins dataset (penguins_no_NA.csv) and creates a descriptive stats pivot table.

import pandas as pd
import sys
from pathlib import Path

try:

    # File paths from Snakemake object
    input_file = snakemake.input.filtered_csv
    
    # pathlib library
    output_file = Path(snakemake.output.stats_csv)
    
    # Configuration parameters
    config = snakemake.config
    group_by = config["stats"]["group_by"]
    values = config["stats"]["values"]
    aggfuncs = config["stats"]["aggfuncs"]
    sort_order = config["stats"]["sort_order"]
    rounding = config["stats"]["rounding"]

    # pandas library (Data Transformation)
    print(f"Loading data from: {input_file}")
    df = pd.read_csv(input_file)

    print("Creating pivot table...")
    stats_table = pd.pivot_table(
        df,
        values=values,
        index=group_by,
        aggfunc=aggfuncs
    )
    
    # Reset index to make grouping columns regular columns
    stats_table = stats_table.reset_index()
    
    # Sort by configured sort order, then by mean of first value column within each group
    if "sex" in sort_order and "sex" in group_by:
        stats_table["sex_sort"] = stats_table["sex"].map(sort_order["sex"])
        sort_cols = ["sex_sort", ("mean", values[0])]
    else:
        sort_cols = [("mean", values[0])]
    stats_table = stats_table.sort_values(by=sort_cols)
    if "sex_sort" in stats_table.columns:
        stats_table = stats_table.drop(columns="sex_sort")
    
    # Round statistics according to configuration
    for stat in aggfuncs:
        if stat == "count":
            precision = rounding["count"]
            for col in values:
                stats_table[(stat, col)] = stats_table[(stat, col)].round(precision).astype(int)
        else:
            if stat in rounding:
                precision = rounding[stat]
                for col in values:
                    stats_table[(stat, col)] = stats_table[(stat, col)].round(precision)
    
    # Flatten MultiIndex columns to make reordering easier
    stats_table.columns = ['_'.join(col).strip('_') if isinstance(col, tuple) else col for col in stats_table.columns.values]
    
    # Reorder columns: group_by columns first, then grouped by variable (all stats for each variable), then count columns at the end
    column_order = group_by.copy()
    for col in values:
        for stat in aggfuncs:
            if stat != "count":
                column_order.append(f"{stat}_{col}")
    # Add count columns at the end
    for col in values:
        column_order.append(f"count_{col}")
    stats_table = stats_table[column_order]
    
    # pathlib library
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # pandas library (CSV Save)
    stats_table.to_csv(output_file, index=False)
    print(f"Successfully created stats table at: {output_file}")

except Exception as e:
    # sys library
    print(f"Error during data stats CSV creation: {e}", file=sys.stderr)
    sys.exit(1)

