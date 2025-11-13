# scripts/data_stats/data_stats_descriptive_plots.py
# This script is called by the 'data_stats_descriptive_plots' rule.
# It loads the filtered penguins dataset (penguins_no_NA.csv) and creates bar chart visualizations for quantitative measurements.

import pandas as pd
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np


def create_measurement_chart(df, measurement, output_file, output_format):
    """
    Create a grouped bar chart showing average values by sex, grouped by species and island,
    with individual observation points overlaid using jitter.
    
    Parameters:
    -----------
    df : pandas.DataFrame
        Dataframe containing the data
    measurement : str
        Name of the measurement column to plot
    output_file : Path
        Path object for the output file
    output_format : str
        Output format for the plot (e.g., 'png', 'pdf')
    """
    # Filter out NA values in sex and measurement columns
    df_plot = df.dropna(subset=["sex", measurement])
    
    # Create a combined category for x-axis grouping: species + island
    df_plot["species_island"] = df_plot["species"] + " - " + df_plot["island"]
    
    # Set up the plot
    fig, ax = plt.subplots(figsize=(14, 6))
    
    # Set random seed for reproducible jitter
    np.random.seed(42)
    
    # Create grouped bar plot showing averages
    sns.barplot(
        data=df_plot,
        x="species_island",
        y=measurement,
        hue="sex",
        ax=ax,
        estimator="mean",
        errorbar=None
    )
    
    # Add individual observation points with jitter using stripplot
    # This aligns better with the categorical positions from barplot
    sns.stripplot(
        data=df_plot,
        x="species_island",
        y=measurement,
        hue="sex",
        ax=ax,
        dodge=True,
        jitter=True,
        size=4,
        alpha=0.4,
        palette=["black", "black"],
        legend=False
    )
    
    # Formatting
    ax.set_xlabel("Species - Island")
    ax.set_ylabel(measurement.replace("_", " ").title())
    ax.set_title(f"Average {measurement.replace('_', ' ').title()} by Sex, Species, and Island")
    ax.legend(title="Sex", loc='center left', bbox_to_anchor=(1, 0.5))
    ax.tick_params(axis="x", rotation=45)
    plt.tight_layout(rect=[0, 0, 0.95, 1])
    plt.subplots_adjust(right=0.92)
    
    # Save the plot
    output_file.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_file, format=output_format, dpi=300)
    plt.close()
    print(f"Successfully created chart at: {output_file}")


try:

    # File paths from Snakemake object
    input_file = snakemake.input.filtered_csv
    
    # Configuration parameters
    config = snakemake.config
    values = config["stats"]["values"]
    
    # pandas library
    print(f"Loading data from: {input_file}")
    df = pd.read_csv(input_file)
    
    # Create bar charts for each quantitative measurement
    output_format = config["stats"]["output_format"]
    
    # Map measurement columns to output file paths
    measurement_to_output = {
        "bill_length_mm": Path(snakemake.output.chart_bill_length),
        "bill_depth_mm": Path(snakemake.output.chart_bill_depth),
        "flipper_length_mm": Path(snakemake.output.chart_flipper_length),
        "body_mass_g": Path(snakemake.output.chart_body_mass)
    }
    
    # Create charts for each measurement
    for measurement in values:
        if measurement in measurement_to_output:
            print(f"Creating chart for {measurement}...")
            create_measurement_chart(
                df,
                measurement,
                measurement_to_output[measurement],
                output_format
            )

except Exception as e:
    # sys library
    print(f"Error during data stats plots creation: {e}", file=sys.stderr)
    sys.exit(1)

