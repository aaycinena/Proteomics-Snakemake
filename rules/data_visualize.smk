# rules/data_visualize.smk
# Rule for visualizing the data.

dataset_key = config["visualize"]["umap"]["input_dataset"]
if dataset_key not in config["paths"]:
    raise ValueError(f"Configured visualize.umap.input_dataset '{dataset_key}' is not defined in config.paths.")


rule data_visualize_umap:
    input:
        dataset_csv=config["paths"][dataset_key]
    
    output:
        umap_plot_euclidean=f"{RUN_DIR}/data_visualize/penguin_umap_plot_euclidean.{config['visualize']['output_format']}",
        umap_plot_manhattan=f"{RUN_DIR}/data_visualize/penguin_umap_plot_manhattan.{config['visualize']['output_format']}",
        umap_plot_cosine=f"{RUN_DIR}/data_visualize/penguin_umap_plot_cosine.{config['visualize']['output_format']}"
    
    conda:
        "../envs/data_visualize.yml"
    
    script:
        "../scripts/data_visualize/data_visualize_umap.py"