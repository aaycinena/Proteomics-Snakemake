# Load the config variable with the configfile command
configfile: "config/config.yml"

# Results directory using the path fromthe config variable
VERSION = config["paths"]["version"]
RUN_DIR = f"results/{VERSION}"
RAW_DATA = config["paths"]["raw_data"]


rule all:
    input:
        config["paths"]["raw_data"],
        config["paths"]["filtered_data"],
        f"{RUN_DIR}/data_stats_descriptive/penguin_summary_stats.csv",
        f"{RUN_DIR}/data_stats_descriptive/penguin_bill_length_mm_chart.{config['stats']['output_format']}",
        f"{RUN_DIR}/data_stats_descriptive/penguin_bill_depth_mm_chart.{config['stats']['output_format']}",
        f"{RUN_DIR}/data_stats_descriptive/penguin_flipper_length_mm_chart.{config['stats']['output_format']}",
        f"{RUN_DIR}/data_stats_descriptive/penguin_body_mass_g_chart.{config['stats']['output_format']}",
        f"{RUN_DIR}/data_stats_GLM/penguin_glm_results.csv",
        f"{RUN_DIR}/data_stats_GLM/penguin_glm_bill_length_mm_plot.{config['stats']['output_format']}",
        f"{RUN_DIR}/data_stats_GLM/penguin_glm_bill_depth_mm_plot.{config['stats']['output_format']}",
        f"{RUN_DIR}/data_stats_GLM/penguin_glm_flipper_length_mm_plot.{config['stats']['output_format']}",
        f"{RUN_DIR}/data_stats_GLM/penguin_glm_body_mass_g_plot.{config['stats']['output_format']}",
        f"{RUN_DIR}/data_visualize/penguin_umap_plot_euclidean.{config['visualize']['output_format']}",
        f"{RUN_DIR}/data_visualize/penguin_umap_plot_manhattan.{config['visualize']['output_format']}",
        f"{RUN_DIR}/data_visualize/penguin_umap_plot_cosine.{config['visualize']['output_format']}"

include: "rules/data_preprocess.smk"
include: "rules/data_stats.smk"
include: "rules/data_visualize.smk"

# Purge rule for cleaning up workflow artifacts
# Set purge parameters in config/config.yml
include: "rules/purge.smk"