# scripts/data_stats/data_stats_glm_csv.py
# This script is called by the 'data_stats_glm_csv' rule.
# It loads the filtered penguins dataset (penguins_no_NA.csv) and fits generalized linear models to determine which variables affect measured values.

import pandas as pd
import sys
from pathlib import Path
import statsmodels.api as sm
from statsmodels.formula.api import glm
import numpy as np


def fit_glm_model(df, response_var, predictors, model_family, significance_threshold):
    """
    Fit a GLM model for a given response variable.
    
    Parameters:
    -----------
    df : pandas.DataFrame
        Dataframe containing the data
    response_var : str
        Name of the response variable column
    predictors : list
        List of predictor variable names
    model_family : str
        GLM family type (e.g., 'gaussian')
    significance_threshold : float
        P-value threshold for significance
    
    Returns:
    --------
    pandas.DataFrame
        Dataframe with model results including coefficients, p-values, etc.
    """
    # Filter out NA values in response variable and all predictors
    required_cols = [response_var] + predictors
    df_model = df.dropna(subset=required_cols)
    
    if len(df_model) == 0:
        print(f"Warning: No valid data for {response_var} after filtering")
        return None
    
    # Build formula string
    # Use C() for categorical encoding of all predictors
    formula_parts = [f"C({pred})" for pred in predictors]
    formula = f"{response_var} ~ " + " + ".join(formula_parts)
    
    try:
        # Fit GLM model
        if model_family == "gaussian":
            model = glm(formula, data=df_model, family=sm.families.Gaussian()).fit()
        elif model_family == "poisson":
            model = glm(formula, data=df_model, family=sm.families.Poisson()).fit()
        elif model_family == "binomial":
            model = glm(formula, data=df_model, family=sm.families.Binomial()).fit()
        else:
            # Default to Gaussian
            model = glm(formula, data=df_model, family=sm.families.Gaussian()).fit()
        
        # Extract model summary statistics
        results = []
        
        # Get confidence intervals
        conf_int = model.conf_int()
        conf_int.columns = ['ci_lower', 'ci_upper']
        
        # Extract coefficients and statistics
        for param_name in model.params.index:
            # Skip intercept if desired, or include it
            coef = model.params[param_name]
            std_err = model.bse[param_name]
            p_value = model.pvalues[param_name]
            ci_lower = conf_int.loc[param_name, 'ci_lower']
            ci_upper = conf_int.loc[param_name, 'ci_upper']
            is_significant = p_value < significance_threshold
            
            # Parse predictor name from parameter name
            # Parameter names are like "C(species)[T.Adelie]" or "C(sex)[T.male]"
            predictor = param_name
            for pred in predictors:
                if param_name.startswith(f"C({pred})"):
                    predictor = pred
                    break
            
            results.append({
                'response_variable': response_var,
                'predictor': predictor,
                'parameter': param_name,
                'coefficient': coef,
                'std_error': std_err,
                'p_value': p_value,
                'ci_lower': ci_lower,
                'ci_upper': ci_upper,
                'significant': is_significant,
                'aic': np.nan,
                'bic': np.nan,
                'r_squared': np.nan,
                'n_observations': np.nan
            })
        
        # Add model-level statistics
        aic = model.aic
        bic = model.bic
        if hasattr(model, 'rsquared'):
            r_squared = model.rsquared
        else:
            r_squared = np.nan
        
        # Add model statistics as a separate row
        results.append({
            'response_variable': response_var,
            'predictor': 'MODEL',
            'parameter': 'MODEL_STATS',
            'coefficient': np.nan,
            'std_error': np.nan,
            'p_value': np.nan,
            'ci_lower': np.nan,
            'ci_upper': np.nan,
            'significant': np.nan,
            'aic': aic,
            'bic': bic,
            'r_squared': r_squared,
            'n_observations': len(df_model)
        })
        
        return pd.DataFrame(results)
    
    except Exception as e:
        print(f"Error fitting GLM for {response_var}: {e}", file=sys.stderr)
        return None


try:
    # File paths from Snakemake object
    input_file = snakemake.input.filtered_csv
    
    # pathlib library
    output_file = Path(snakemake.output.glm_results)
    
    # Configuration parameters
    config = snakemake.config
    values = config["stats"]["values"]
    
    # GLM-specific configuration
    glm_config = config["stats"]["glm"]
    predictors = glm_config["predictors"]
    model_family = glm_config["model_family"]
    significance_threshold = glm_config["significance_threshold"]
    
    # pandas library (Data Transformation)
    print(f"Loading data from: {input_file}")
    df = pd.read_csv(input_file)
    
    # Fit GLM models for each measurement variable
    all_results = []
    
    for response_var in values:
        print(f"Fitting GLM for {response_var}...")
        result_df = fit_glm_model(
            df,
            response_var,
            predictors,
            model_family,
            significance_threshold
        )
        
        if result_df is not None:
            all_results.append(result_df)
            print(f"  Model fitted successfully. AIC: {result_df[result_df['predictor'] == 'MODEL']['aic'].values[0]:.2f}")
        else:
            print(f"  Failed to fit model for {response_var}")
    
    # Combine all results
    if all_results:
        combined_results = pd.concat(all_results, ignore_index=True)
        
        # Reorder columns for better readability
        base_cols = ['response_variable', 'predictor', 'parameter', 'coefficient', 
                     'std_error', 'p_value', 'ci_lower', 'ci_upper', 'significant']
        extra_cols = [col for col in combined_results.columns if col not in base_cols]
        column_order = base_cols + extra_cols
        combined_results = combined_results[column_order]
        
        # pathlib library
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # pandas library (CSV Save)
        combined_results.to_csv(output_file, index=False)
        print(f"Successfully created GLM results at: {output_file}")
    else:
        print("Error: No GLM models were successfully fitted", file=sys.stderr)
        sys.exit(1)

except Exception as e:
    # sys library
    print(f"Error during GLM analysis: {e}", file=sys.stderr)
    sys.exit(1)

