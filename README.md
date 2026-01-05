# Financial Reporting Quality Analysis

This project performs a sensitivity analysis to understand the drivers of Integrated Reporting Quality (IRQ), specifically focusing on Corporate Governance, Financial characteristics, and Macroeconomic factors.

## Overview

The analysis pipeline includes:
1.  **Data Preprocessing**: Cleaning and formatting the financial dataset.
2.  **Variable Calculation**: Computing Tobin's Q and standardizing variables.
3.  **Composite Scoring**: Creating composite indices for Corporate Governance, Financial, and Macroeconomic categories.
4.  **Modeling**: Fitting an OLS interaction model (`Michelon_IRQ ~ CG_Comp * Fin_Comp * Mac_Comp`).
5.  **Sensitivity Analysis**: Performing Sobol Sensitivity Analysis to quantify the main and total effects of each composite factor on IRQ.

## Prerequisites

The project requires Python and the following libraries:
-   pandas
-   numpy
-   statsmodels
-   scipy

See `requirements.txt` for specific version constraints.

## Installation

1.  Ensure you have Python installed.
2.  Install the required dependencies using pip:

```bash
pip install -r requirements.txt
```

## Usage

1.  Ensure your dataset is named `balanced data for analysis.xlsx - Sheet1.csv` and is located in the same directory as the script.
    *   *Note: You can modify the `file_path` variable in `main.py` if your filename differs.*
2.  Run the main analysis script:

```bash
python main.py
```

## Methodology

### Variables
The analysis groups variables into three main components:
*   **Corporate Governance (CG)**: Board Size, Board Independence, Institutional Ownership, Management Ownership, Board Gender.
*   **Financial (Fin)**: Firm Size, Financial Leverage.
*   **Macroeconomic (Mac)**: Interest Rate, GDP.

### Analysis
*   **Composite Scores**: Variables are standardized (Z-score) and averaged to form composite scores for each group.
*   **Sobol Analysis**: A variance-based sensitivity analysis is used to determine how much of the variability in IRQ can be attributed to each composite factor (S1) and its interactions (ST).

## Output

The script prints a summary table containing the Sobol Sensitivity Indices (Main Effect and Total Effect) for each component.