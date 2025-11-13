# GLM Coefficient Plots for UMAP Feature Selection

## Goal

* Validate statistical hypotheses for UMAP feature selection by analyzing GLM coefficient plots.
* Each plot models one continuous measurement (e.g., `body_mass_g`) against categorical predictors (`species`, `sex`, `island`, `year`).

## How to Read the Plots

* **Each Plot:** Models one **dependent variable** ($y$), as shown in its title (e.g., "GLM Coefficients for Body Mass G").
* **Dashed Line at 0:** The "no effect" line.
* **The Dot:** Shows the effect's size and direction.
    * **Positive (right of 0):** Increases the outcome (e.g., `sex: male` increases `Body Mass G`).
    * **Negative (left of 0):** Decreases the outcome (e.g., `species: Gentoo` decreases `Bill Depth Mm`).
* **The Color:** Shows statistical significance.
    * **Blue (Significant):** The effect is real (error bar does *not* cross 0).
    * **Gray (Not Significant):** The effect is not statistically significant (error bar *does* cross 0).
* **Reference Levels:** Effects are compared to a baseline: `Adelie` (species), `female` (sex), and `Biscoe` (island). For example, `sex: male` shows the effect *compared to a female*.

---

## Hypothesis Validation

### Hypothesis 1: `sex` is a major confounder.

* **Result:** `sex: male` is **Blue (Significant)** with a large positive coefficient in all four models.
* **Conclusion:** Confirmed. `sex` is a major, consistent variable. This justifies stratifying the data by sex.

### Hypothesis 2: `island` is noise.

* **Result:** `island` variables are **Gray (Not Significant)** in nearly all models.
* **Conclusion:** Supported. `island` is not a primary driver of variance and can be omitted.

### Hypothesis 3: `species` is the primary signal.

* **Result:** `species` variables are **Blue (Significant)** and have the largest effect sizes in almost every model.
* **Conclusion:** Confirmed. `species` is the dominant factor driving measurement differences.

---

## Final Justification for UMAP

1.  **Control for `sex`:** `sex` is a significant confounder.
    * **Action:** Justifies subsetting the data (female-only in the current workflow) to control for this variance.
2.  **Ignore `island`:** `island` is not significant.
    * **Action:** Justifies omitting it from the UMAP analysis.
3.  **Focus on `species`:** `species` is the primary, significant signal.
    * **Action:** Confirms `species` is the key signal for UMAP to recover.

Controlling for `sex` should allow UMAP to more effectively cluster on the `species` signal.