# Validating a Data-Driven UMAP Workflow

## Overview

This document explains how generalized linear models (GLMs) inform the preprocessing choices that precede UMAP in the Palmer Penguins workflow. Statistical validation keeps the dimensionality-reduction stage focused on the biological signal of interest instead of confounding variation.

## Hypothesis

Continuous measurements (body mass, flipper length, bill length, bill depth) vary systematically with categorical predictors (species, sex, island, year). Estimating those relationships with GLMs reveals which covariates must be controlled before running UMAP.

## Core Assumptions from Descriptive Stats

1. **Sex is a major confounder:** Males tend to be larger, injecting variance that obscures species structure.
2. **Island adds limited signal:** Once species and sex are in the model, island effects are minor.
3. **Species remains the dominant signal:** After accounting for sex, species differences should still drive most variation.

## Proposed Workflow

### Step 1 · Fit GLMs
Fit separate GLMs for each measurement (`body_mass_g`, `flipper_length_mm`, `bill_length_mm`, `bill_depth_mm`) using predictors `species`, `sex`, `island`, and `year`. Export coefficients, standard errors, p-values, confidence intervals, and diagnostics to `results/{version}/data_stats_GLM/` via `data_stats_glm_csv.py` and `data_stats_glm_plots.py`.

### Step 2 · Interpret Effects
Check that:
- Sex terms are significant, confirming sex-driven variance.
- Island terms are largely insignificant, supporting their exclusion from downstream features.
- Species terms stay significant, validating the primary signal targeted by UMAP.
If observations diverge from these expectations, revisit feature engineering or model specification before continuing.

### Step 3 · Stratify by Sex
Apply the `data_female_only` rule (`scripts/data_preprocess/data_female_only.py`) to create a female-only dataset. Removing male observations limits sex-related spread and keeps subsequent analysis centered on species differentiation.

### Step 4 · Run UMAP
Execute `scripts/data_visualize/data_visualize_umap.py` on the female-only table. Use numeric features (`body_mass_g`, `flipper_length_mm`, `bill_length_mm`, `bill_depth_mm`); label points by species; sweep the configured combinations of distance metric (euclidean, manhattan, cosine), `n_neighbors`, and `min_dist`.

### Step 5 · Visualize and Assess
Render the parameter grid of UMAP plots. Expect three well-separated clusters aligned with species labels. Substantial overlap signals the need to revisit earlier steps (e.g., checkout GLM results or preprocessing thresholds).

## Benefits

- **Evidence-driven preprocessing:** GLMs justify the female-only stratification and feature selection.
- **Improved interpretability:** UMAP focuses on species structure rather than sex-driven variance.
- **Reproducibility:** Each decision is implemented in Snakemake rules, making reruns deterministic and auditable.

## Implementation Notes

- GLM outputs originate from `rules/data_stats.smk` invoking `data_stats_glm_csv.py` and `data_stats_glm_plots.py`.
- Sex stratification lives in `rules/data_preprocess.smk` via the `data_female_only` rule.
- UMAP visualizations come from `rules/data_visualize.smk`, which runs `scripts/data_visualize/data_visualize_umap.py`.
- Generated artifacts (statistics tables, GLM plots, UMAP grids) feed documentation such as the README and `workflow_dag.png`.

