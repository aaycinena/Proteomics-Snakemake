# scripts/data_visualize/data_visualize_umap.py
# This script is called by the 'data_visualize_umap' rule.
# It loads the filtered penguins dataset (penguins_no_NA.csv) and visualizes with UMAP.

import pandas as pd
import sys
from pathlib import Path
import itertools
import warnings
import umap
import matplotlib.pyplot as plt
import seaborn as sns

# Suppress FutureWarning from scikit-learn about 'force_all_finite' being renamed to 'ensure_all_finite'
# This warning originates from umap-learn's internal use of scikit-learn and does not affect functionality
warnings.filterwarnings('ignore', category=FutureWarning)

try:

    # File paths from Snakemake object
    input_file = snakemake.input.dataset_csv
    output_files = {
        "euclidean": Path(snakemake.output.umap_plot_euclidean),
        "manhattan": Path(snakemake.output.umap_plot_manhattan),
        "cosine": Path(snakemake.output.umap_plot_cosine)
    }

    # pathlib library
    for output_file in output_files.values():
        output_file.parent.mkdir(parents=True, exist_ok=True)

    # Get visualization configuration from config
    output_format = snakemake.config["visualize"]["output_format"]
    umap_config = snakemake.config["visualize"]["umap"]
    features = umap_config["features"]
    label_column = umap_config["label_column"]
    n_neighbors_list = umap_config["n_neighbors"]
    min_dist_list = umap_config["min_dist"]
    metrics = umap_config["metric"]
    random_state = umap_config["random_state"]

    # pandas library
    print(f"Loading UMAP input dataset from: {input_file}")
    df = pd.read_csv(input_file)
    print(f"Selecting features: {features}")
    df_features = df[features].copy()
    print(f"Original rows: {len(df_features)}")
    # Filter out rows with missing values in feature columns (required for UMAP)
    df_features_clean = df_features.dropna()
    print(f"Rows after dropping missing values in features: {len(df_features_clean)}")
    df_labels = df.loc[df_features_clean.index, label_column]

    # itertools library
    param_combinations = list(itertools.product(n_neighbors_list, min_dist_list))

    # Loop over each metric and create a separate plot
    for metric in metrics:
        output_file = output_files[metric]
        print(f"\nCreating UMAP parameter grid for metric: {metric}")
        
        # matplotlib library
        fig, axes = plt.subplots(3, 3, figsize=(18, 18))
        
        # Loop through each combination and create UMAP plot
        for idx, (n_neighbors, min_dist) in enumerate(param_combinations):
            row = idx // 3
            col = idx % 3
            ax = axes[row, col]
            
            print(f"Running UMAP with metric={metric}, n_neighbors={n_neighbors}, min_dist={min_dist}...")
            
            # umap library
            reducer = umap.UMAP(
                n_neighbors=n_neighbors,
                min_dist=min_dist,
                metric=metric,
                random_state=random_state
            )
            umap_embedding = reducer.fit_transform(df_features_clean)
            
            # seaborn library
            sns.scatterplot(
                x=umap_embedding[:, 0], 
                y=umap_embedding[:, 1], 
                hue=df_labels, 
                palette="Set2",
                ax=ax
            )
            
            # matplotlib library
            ax.set_title(f"n_neighbors={n_neighbors}, min_dist={min_dist}")
            ax.set_xlabel("UMAP 1")
            ax.set_ylabel("UMAP 2")
        
        # matplotlib library
        plt.tight_layout()
        plt.savefig(output_file, format=output_format)
        plt.close()
        print(f"Successfully created UMAP grid plot at: {output_file}")

except Exception as e:
    # sys library
    print(f"Error during data visualization: {e}", file=sys.stderr)
    sys.exit(1)
    
