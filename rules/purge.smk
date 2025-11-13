# rules/purge.smk
# Rule for cleaning up workflow artifacts (results, data, cache, and DAG)

rule purge:
    params:
        purge_results = "rm -rf results" if config.get("purge", {}).get("purge_results", True) else "true",
        purge_data = f"rm -f {RAW_DATA}" if config.get("purge", {}).get("purge_data", True) else "true",
        purge_cache_cmd = "rm -rf .snakemake" if config.get("purge", {}).get("purge_cache", False) else "true"
    shell:
        "{params.purge_results} && "
        "{params.purge_data} && "
        "rm -f workflow_dag.png && "
        "{params.purge_cache_cmd}"

