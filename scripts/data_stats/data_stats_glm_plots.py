# scripts/data_stats/data_stats_glm_plots.py
# This script is called by the 'data_stats_glm_plots' rule.
# It creates coefficient plots (forest plots) for GLM results showing which predictors are significant.

import pandas as pd
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import re


def parse_parameter_label(parameter_name):
    """
    Extract readable label from parameter name.
    
    Parameters:
    -----------
    parameter_name : str
        Parameter name like "C(species)[T.Chinstrap]" or "C(sex)[T.male]"
    
    Returns:
    --------
    str
        Readable label like "species: Chinstrap" or "sex: male"
    """
    # Pattern: C(predictor)[T.level]
    match = re.match(r"C\(([^)]+)\)\[T\.([^\]]+)\]", parameter_name)
    if match:
        predictor = match.group(1)
        level = match.group(2)
        return f"{predictor}: {level}"
    return parameter_name


def create_coefficient_plot(df_plot, response_var, output_file, output_format, significance_threshold):
    """
    Create a coefficient plot (forest plot) for GLM results.
    
    Parameters:
    -----------
    df_plot : pandas.DataFrame
        Dataframe containing GLM results for one response variable
    response_var : str
        Name of the response variable
    output_file : Path
        Path object for the output file
    output_format : str
        Output format for the plot (e.g., 'svg', 'png', 'pdf')
    significance_threshold : float
        P-value threshold for significance
    """
    # Filter out intercept and MODEL_STATS rows
    df_plot = df_plot[
        (df_plot['predictor'] != 'Intercept') & 
        (df_plot['predictor'] != 'MODEL')
    ].copy()
    
    if len(df_plot) == 0:
        print(f"Warning: No valid data to plot for {response_var}")
        return
    
    # Parse parameter labels for readability
    df_plot['label'] = df_plot['parameter'].apply(parse_parameter_label)
    
    # Sort by predictor, then by coefficient value
    df_plot = df_plot.sort_values(['predictor', 'coefficient'])
    
    # Create y-axis positions
    df_plot['y_pos'] = range(len(df_plot))
    
    # Set up the plot
    fig, ax = plt.subplots(figsize=(10, max(6, len(df_plot) * 0.4)))
    
    # Color-code by significance
    colors = df_plot['significant'].apply(
        lambda x: '#2E86AB' if x else '#6C757D'  # Blue for significant, gray for non-significant
    )
    
    # Plot coefficients as points
    ax.scatter(
        df_plot['coefficient'],
        df_plot['y_pos'],
        c=colors,
        s=100,
        zorder=3,
        alpha=0.7
    )
    
    # Add error bars for confidence intervals
    yerr_lower = df_plot['coefficient'] - df_plot['ci_lower']
    yerr_upper = df_plot['ci_upper'] - df_plot['coefficient']
    
    ax.errorbar(
        df_plot['coefficient'],
        df_plot['y_pos'],
        xerr=[yerr_lower, yerr_upper],
        fmt='none',
        color='gray',
        alpha=0.5,
        capsize=3,
        capthick=1,
        zorder=2
    )
    
    # Add vertical line at zero
    ax.axvline(x=0, color='black', linestyle='--', linewidth=0.8, alpha=0.5, zorder=1)
    
    # Set y-axis labels
    ax.set_yticks(df_plot['y_pos'])
    ax.set_yticklabels(df_plot['label'])
    
    # Formatting
    response_label = response_var.replace('_', ' ').title()
    ax.set_xlabel('Coefficient', fontsize=12)
    ax.set_ylabel('Predictor Level', fontsize=12)
    ax.set_title(f'GLM Coefficients for {response_label}\n(Blue = significant, Gray = not significant)', fontsize=14)
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    
    # Invert y-axis so top predictor is at top
    ax.invert_yaxis()
    
    plt.tight_layout()
    
    # Save the plot
    output_file.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_file, format=output_format, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Successfully created GLM coefficient plot at: {output_file}")


try:
    # File paths from Snakemake object
    input_file = snakemake.input.glm_results
    
    # Configuration parameters
    config = snakemake.config
    values = config["stats"]["values"]
    output_format = config["stats"]["output_format"]
    significance_threshold = config["stats"]["glm"]["significance_threshold"]
    
    # pandas library
    print(f"Loading GLM results from: {input_file}")
    df = pd.read_csv(input_file)
    
    # Map response variables to output file paths
    response_to_output = {
        "bill_length_mm": Path(snakemake.output.glm_plot_bill_length),
        "bill_depth_mm": Path(snakemake.output.glm_plot_bill_depth),
        "flipper_length_mm": Path(snakemake.output.glm_plot_flipper_length),
        "body_mass_g": Path(snakemake.output.glm_plot_body_mass)
    }
    
    # Create plots for each response variable
    for response_var in values:
        if response_var in response_to_output:
            print(f"Creating coefficient plot for {response_var}...")
            df_plot = df[df['response_variable'] == response_var].copy()
            
            create_coefficient_plot(
                df_plot,
                response_var,
                response_to_output[response_var],
                output_format,
                significance_threshold
            )

except Exception as e:
    # sys library
    print(f"Error during GLM plots creation: {e}", file=sys.stderr)
    sys.exit(1)

