#!/bin/bash

#  -- HOW TO EXECUTE THIS SCRIPT FROM TERMINAL -- #
#
#    # Make this script executable (run once)
#    chmod +x run.sh
#
#    # Activate conda environment
#    conda activate snakemake
#
#    # Run this script
#    ./run.sh
#
# ------------------------------------------------ #

# Check if snakemake command is available
if ! command -v snakemake &> /dev/null
then
    echo "Error: 'snakemake' command not found."
    echo "Please activate your 'snakemake' conda environment first:"
    exit 1
fi

echo "--- [STEP 1/2] Running main workflow... ---"
snakemake --use-conda --cores 10 all

echo ""
echo "--- [STEP 2/2] Workflow complete. Attempting to generate DAG image... ---"

# Check if 'dot' (from Graphviz) is available for DAG generation
if ! command -v dot &> /dev/null
then
    echo "Your 'snakemake' environment needs graphviz to create the DAG image."
    echo "To fix, run: conda activate snakemake && conda install -c conda-forge graphviz"
    exit 1
fi

# Get the workflow structure (snakemake --dag), pipe it (|) to
# graphviz (dot - Tpng) and save (> woflow_dag.png)
snakemake --dag | dot -Tpng > workflow_dag.png

echo "--- Done. Image saved to workflow_dag.png ---"