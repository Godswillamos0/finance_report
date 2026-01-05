import pandas as pd
import numpy as np
import statsmodels.api as sm
from statsmodels.formula.api import ols
import os

# ==========================================
# 1. FILE CONFIGURATION
# ==========================================
# CHANGE THIS to your actual filename if it is different
file_path = "balanced data for analysis.xlsx - Sheet1.csv"

if not os.path.exists(file_path):
    print(f"ERROR: File '{file_path}' not found. Please check the filename or path.")
else:
    # Load the dataset
    df = pd.read_csv(file_path)

    # Set the correct header (row 0 contains variable names) [cite: 1]
    df.columns = df.iloc[0]
    df = df.drop(0).reset_index(drop=True)

    # Define variable groups as per Research Objectives 
    cg_vars = ['Board_Size', 'Board_Indep', 'Inst_Owner', 'Mang_Owner', 'Board_Gender']
    fin_vars = ['Firm_Size', 'Financial_Leverage']
    mac_vars = ['Int_Rate', 'GDP']
    performance_vars = ['ROE', 'ROA', 'HISTORICAL_MARKET_CAP', 'Total_Assets']

    # Convert columns to numeric
    all_vars = cg_vars + fin_vars + mac_vars + performance_vars + ['Michelon_IRQ']
    for col in all_vars:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    # Calculate Tobin's Q as defined in the methodology 
    df['Tobin_Q'] = df['HISTORICAL_MARKET_CAP'] / df['Total_Assets']

    # Drop missing values to ensure a balanced analysis
    df_model = df.dropna(subset=all_vars + ['Tobin_Q']).copy()

    # ==========================================
    # 2. COMPOSITE SCORE CALCULATION
    # ==========================================
    # Standardizing variables to create equal-weight composites [cite: 1, 118]
    for col in cg_vars + fin_vars + mac_vars:
        df_model[f'{col}_norm'] = (df_model[col] - df_model[col].mean()) / df_model[col].std()

    df_model['CG_Comp'] = df_model[[f'{v}_norm' for v in cg_vars]].mean(axis=1)
    df_model['Fin_Comp'] = df_model[[f'{v}_norm' for v in fin_vars]].mean(axis=1)
    df_model['Mac_Comp'] = df_model[[f'{v}_norm' for v in mac_vars]].mean(axis=1)

    # ==========================================
    # 3. INTERACTION MODEL (SURROGATE FOR SOBOL)
    # ==========================================
    interaction_formula = "Michelon_IRQ ~ CG_Comp * Fin_Comp * Mac_Comp"
    model_inter = ols(interaction_formula, data=df_model).fit()

    # ==========================================
    # 4. SOBOL SENSITIVITY ANALYSIS
    # ==========================================
    composites = ['CG_Comp', 'Fin_Comp', 'Mac_Comp']
    bounds = df_model[composites].agg(['min', 'max']).values

    def predict_irq(X):
        temp = pd.DataFrame(X, columns=composites)
        return model_inter.predict(temp)

    N = 5000 
    np.random.seed(42)
    A = np.random.uniform(bounds[0], bounds[1], (N, 3))
    B = np.random.uniform(bounds[0], bounds[1], (N, 3))

    f_A, f_B = predict_irq(A), predict_irq(B)
    total_var = np.var(np.concatenate([f_A, f_B]))

    sobol_results = []
    for i in range(3):
        Ci = B.copy()
        Ci[:, i] = A[:, i]
        f_Ci = predict_irq(Ci)
        
        s1 = np.cov(f_B, f_Ci)[0, 1] / total_var  # First-order index
        st = np.mean((f_A - f_Ci)**2) / (2 * total_var)  # Total-effect index
        
        sobol_results.append({
            'Component': ['Corporate Governance', 'Financial', 'Macroeconomic'][i],
            'S1 (Main)': round(s1, 4),
            'ST (Total)': round(st, 4)
        })

    print(pd.DataFrame(sobol_results))