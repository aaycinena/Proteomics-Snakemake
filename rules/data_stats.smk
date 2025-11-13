# rules/data_stats.smk
# Rules for filtering and creating the descriptive stats pivot table and visualizations.

rule data_stats_descriptive_csv:
    input:
        filtered_csv=config["paths"]["filtered_data"]

    output:
        stats_csv=f"{RUN_DIR}/data_stats_descriptive/penguin_summary_stats.csv"
    
    conda:
        "../envs/data_stats.yml"
    
    script:
        "../scripts/data_stats/data_stats_descriptive_csv.py"


rule data_stats_descriptive_plots:
    input:
        filtered_csv=config["paths"]["filtered_data"]

    output:
        chart_bill_length=f"{RUN_DIR}/data_stats_descriptive/penguin_bill_length_mm_chart.{config['stats']['output_format']}",
        chart_bill_depth=f"{RUN_DIR}/data_stats_descriptive/penguin_bill_depth_mm_chart.{config['stats']['output_format']}",
        chart_flipper_length=f"{RUN_DIR}/data_stats_descriptive/penguin_flipper_length_mm_chart.{config['stats']['output_format']}",
        chart_body_mass=f"{RUN_DIR}/data_stats_descriptive/penguin_body_mass_g_chart.{config['stats']['output_format']}"
    
    conda:
        "../envs/data_stats.yml"
    
    script:
        "../scripts/data_stats/data_stats_descriptive_plots.py"


rule data_stats_glm_csv:
    input:
        filtered_csv=config["paths"]["filtered_data"]

    output:
        glm_results=f"{RUN_DIR}/data_stats_GLM/penguin_glm_results.csv"
    
    conda:
        "../envs/data_stats.yml"
    
    script:
        "../scripts/data_stats/data_stats_glm_csv.py"


rule data_stats_glm_plots:
    input:
        glm_results=f"{RUN_DIR}/data_stats_GLM/penguin_glm_results.csv"

    output:
        glm_plot_bill_length=f"{RUN_DIR}/data_stats_GLM/penguin_glm_bill_length_mm_plot.{config['stats']['output_format']}",
        glm_plot_bill_depth=f"{RUN_DIR}/data_stats_GLM/penguin_glm_bill_depth_mm_plot.{config['stats']['output_format']}",
        glm_plot_flipper_length=f"{RUN_DIR}/data_stats_GLM/penguin_glm_flipper_length_mm_plot.{config['stats']['output_format']}",
        glm_plot_body_mass=f"{RUN_DIR}/data_stats_GLM/penguin_glm_body_mass_g_plot.{config['stats']['output_format']}"
    
    conda:
        "../envs/data_stats.yml"
    
    script:
        "../scripts/data_stats/data_stats_glm_plots.py"


