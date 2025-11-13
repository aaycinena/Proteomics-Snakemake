# rules/data_preprocess.smk
# Rules for downloading and filtering the raw dataset

rule data_get:
    output:
        raw_csv=config["paths"]["raw_data"]
    
    params:
        url=config["data_preprocess"]["data_get"]["url"]
    
    conda:
        "../envs/data_preprocess.yml"
    
    script:
        "../scripts/data_preprocess/data_get.py"


rule data_no_NA:
    output:
        filtered_csv=config["paths"]["filtered_data"]
    
    input:
        raw_csv=config["paths"]["raw_data"]
    
    conda:
        "../envs/data_preprocess.yml"
    
    script:
        "../scripts/data_preprocess/data_no_NA.py"


rule data_female_only:
    input:
        filtered_csv=config["paths"]["filtered_data"]
    
    output:
        female_csv=config["paths"]["female_only_data"]
    
    conda:
        "../envs/data_preprocess.yml"
    
    script:
        "../scripts/data_preprocess/data_female_only.py"

