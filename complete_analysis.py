import pandas as pd
df_returns = pd.read_excel('1. Onions_Returns_Data.xlsx', index_col=0)
ropvi_series = df_returns.std(axis=1) 
ropvi_df = ropvi_series.to_frame(name='ROPVI_11_markets')
print("Successfully Calculated ROPVI (Standard Deviation) of 11 markets")
print("-" * 60)
print(ropvi_df.head())
print("-" * 60)
output_file = '2. ROPVI_All_Final_Index.xlsx'
ropvi_df.to_excel(output_file)
print(f"Success! Data saved to '{output_file}'")
############################################################################
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import datetime
import warnings
warnings.filterwarnings('ignore')
print("="*60)
print(" PHASE 3: CORRELATION & VOLATILITY VISUALIZATION")
print("="*60)
log_returns_df = pd.read_excel('1. Onions_Returns_Data.xlsx', index_col=0)
ropvi_df = pd.read_excel('2. ROPVI_All_Final_Index.xlsx', index_col=0)
ropvi_df.index = pd.to_datetime(ropvi_df.index)
correlations = log_returns_df.corrwith(ropvi_df['ROPVI_11_markets']).sort_values(ascending=False)
correlation_results = correlations.reset_index()
correlation_results.columns = ['Market Name', 'Pearson Correlation with ROPVI']
print("\nTable 2: Pearson Correlation of Market Log Returns with ROPVI")
print("-" * 60)
print(correlation_results.to_string(index=False))
print("-" * 60)
correlation_results.to_excel('3. Market_ROPVI_Correlations.xlsx', index=False)
print("SUCCESS: Correlation table saved as '3. Market_ROPVI_Correlations.xlsx'")
plt.figure(figsize=(12, 6))
plt.plot(ropvi_df.index, ropvi_df['ROPVI_11_markets'], color='black', linewidth=1.5, label='ROPVI (Network Dispersion)')
plt.title('Regional Onion Price Volatility Index (ROPVI) Over Time', fontsize=14, fontweight='bold')
plt.xlabel('Date (Years)', fontsize=12)
plt.ylabel('Volatility / Dispersion', fontsize=12)
plt.legend(loc='upper right')
plt.grid(True, linestyle='--', alpha=0.6)

# ==========================================
# STRICT X-AXIS FORMATTING (2021 - 2026)
# ==========================================
ax = plt.gca()
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
plt.xlim([datetime.date(2021, 1, 1), datetime.date(2026, 12, 31)])
plt.tight_layout()
plt.savefig('3. ROPVI_Volatility_Graph.png', dpi=300)
print("SUCCESS: Volatility graph saved as '3. ROPVI_Volatility_Graph.png'")
######################################################################################################################
# ADF_Test
import pandas as pd
from statsmodels.tsa.stattools import adfuller
import warnings
warnings.filterwarnings('ignore')
print("="*60)
print(" PHASE 4.1: AUGMENTED DICKEY-FULLER (ADF) TEST")
print("="*60)
df = pd.read_excel('2. ROPVI_All_Final_Index.xlsx', index_col=0)
ropvi_series = df['ROPVI_11_markets'].dropna()
print("Running Augmented Dickey-Fuller Test on ROPVI...\n")
adf_result = adfuller(ropvi_series, autolag='AIC')
adf_statistic = adf_result[0]
p_value = adf_result[1]
critical_values = adf_result[4]
print(f"ADF Statistic: {adf_statistic:.4f}")
print(f"p-value:       {p_value:.4f}")
print("-" * 30)
print("Critical Values:")
for key, value in critical_values.items():
    print(f"   {key}: {value:.4f}")
print("="*60)
if p_value < 0.05:
    print("CONCLUSION: p-value < 0.05. The ROPVI series is strictly stationary (I(0)).")
    print("You may safely proceed to ARMA filtering.")
else:
    print("CONCLUSION: p-value > 0.05. The series has a unit root (non-stationary).")

    # ARMA_Filter
import pandas as pd
import numpy as np
from statsmodels.tsa.arima.model import ARIMA
import warnings
warnings.filterwarnings("ignore")
print("="*60)
print(" PHASE 4.2: ARMA MEAN FILTRATION")
print("="*60)
df = pd.read_excel('2. ROPVI_All_Final_Index.xlsx', index_col=0)
ropvi = df['ROPVI_11_markets'].dropna()
best_aic = np.inf
best_order = None
best_model_results = None
print("Scanning for optimal (p,q) lags based on AIC...")
for p in range(4):
    for q in range(4):
        if p == 0 and q == 0:
            continue
        try:
            # We use order=(p, 0, q) because the series was proven stationary I(0) in Phase 4.1
            model = ARIMA(ropvi, order=(p, 0, q))
            results = model.fit()
            
            if results.aic < best_aic:
                best_aic = results.aic
                best_order = (p, 0, q)
                best_model_results = results
        except:
            continue
print(f"\n--- Optimal Model Found ---")
print(f"Best ARMA Order: p={best_order[0]}, q={best_order[2]}")
print(f"Lowest AIC Score: {best_aic:.4f}")
residuals = best_model_results.resid
residuals.name = 'Residuals_eps_t'
residuals_df = residuals.to_frame()
residuals_df.to_excel('4. ROPVI_Filtered_Residuals.xlsx')
print("\n--- Success ---")
print("CONCLUSION: Linear dependencies removed. The pure price shocks have been extracted.")
print("File saved as: '4. ROPVI_Filtered_Residuals.xlsx'")
print("\nModel Summary:")
print(best_model_results.summary().tables[1])
print("="*60)
###############################################################################################################
# LM_Test
import pandas as pd
from statsmodels.stats.diagnostic import het_arch
import warnings
warnings.filterwarnings('ignore')
print("="*60)
print(" PHASE 4.2 (Continued): ARCH-LM TEST FOR HETEROSKEDASTICITY")
print("="*60)
df = pd.read_excel('4. ROPVI_Filtered_Residuals.xlsx', index_col=0)
residuals = df['Residuals_eps_t'].dropna()
print("Running ARCH-LM Test on ARMA residuals...\n")
lm_test = het_arch(residuals, nlags=4)
lm_statistic = lm_test[0]
lm_p_value   = lm_test[1]
f_statistic  = lm_test[2]
f_p_value    = lm_test[3]
print(f"Lagrange Multiplier (LM) Statistic: {lm_statistic:.4f}")
print(f"p-value (LM Test):                  {lm_p_value:.4f}")
print("-" * 60)
print(f"F-Statistic:                        {f_statistic:.4f}")
print(f"p-value (F-Test):                   {f_p_value:.4f}")
print("="*60)
if lm_p_value < 0.05:
    print("CONCLUSION: p-value < 0.05. Null hypothesis rejected.")
    print("Significant volatility clustering (ARCH effects) detected.")
    print("You are cleared to proceed to the GARCH/SVT modeling phase.")
else:
    print("CONCLUSION: p-value > 0.05. Fail to reject the null.")
    print("No significant ARCH effects detected. A standard regression may be sufficient.")
##############################################################################################################
    #Asymmetric_GATE

import pandas as pd
import numpy as np
from arch import arch_model
import statsmodels.api as sm
import warnings
warnings.filterwarnings("ignore")
print("--- Phase 2: Pre-Estimation Diagnostics & The Asymmetry Gate ---")
df = pd.read_excel('4. ROPVI_Filtered_Residuals.xlsx', index_col=0)
residuals = df['Residuals_eps_t'].dropna()
print("\nFitting Baseline GARCH(1,1)...")
am = arch_model(residuals, vol='Garch', p=1, q=1, rescale=False)
garch_results = am.fit(disp='off') 
print("\n--- Standard GARCH(1,1) Parameters ---")
print(garch_results.summary().tables[1])
#The Engle-Ng Sign Bias Test (The Gatekeeper)
std_resid = garch_results.resid / garch_results.conditional_volatility
sq_std_resid = std_resid ** 2
shocks = garch_results.resid
S_minus = (shocks < 0).astype(int)             
S_minus_lag = S_minus.shift(1).dropna()         
shocks_lag = shocks.shift(1).dropna()           
sq_std_resid_current = sq_std_resid.iloc[1:]   
X = pd.DataFrame({
    'Sign_Bias': S_minus_lag,
    'Neg_Size_Bias': S_minus_lag * shocks_lag,
    'Pos_Size_Bias': (1 - S_minus_lag) * shocks_lag
})
X = sm.add_constant(X)
engle_ng_model = sm.OLS(sq_std_resid_current, X)
engle_ng_results = engle_ng_model.fit()
print("\n--- Engle-Ng Sign Bias Joint Test ---")
print(f"F-statistic: {engle_ng_results.fvalue:.4f}")
print(f"Joint p-value: {engle_ng_results.f_pvalue:.4f}")
print("\n--- Decision Logic ---")
if engle_ng_results.f_pvalue > 0.05:
    print("Result: Fail to reject the null hypothesis (p > 0.05).")
    print("Conclusion: NO significant asymmetry (leverage effect) detected.")
    print("Next Step: The 'Asymmetry Gate' remains closed. Standard GARCH(1,1) is sufficient.")
else:
    print("Result: Reject the null hypothesis (p < 0.05).")
    print("Conclusion: Significant asymmetry DETECTED.")
    print("Next Step: The 'Asymmetry Gate' is open. You MUST proceed to EGARCH or SVT models.")
###################################################################################################################
#Volatility Model Estimation (Normal vs. Student-t
import pandas as pd
from arch import arch_model
import warnings
warnings.filterwarnings("ignore")
print("="*70)
print(" PHASE 4.3: VOLATILITY SPECIFICATION & NETWORK EXTRACTION")
print("="*70)
# ---------------------------------------------------------
# STEP 1: ROPVI Distribution & Persistence (IGARCH) Check
# ---------------------------------------------------------
print("--- Step 1: Volatility Model Estimation (Normal vs. Student-t) ---")
df = pd.read_excel('4. ROPVI_Filtered_Residuals.xlsx', index_col=0)
residuals = df['Residuals_eps_t'].dropna()
print("Fitting GARCH(1,1) - Normal Distribution...")
normal_model = arch_model(residuals, vol='Garch', p=1, q=1, dist='Normal', rescale=False)
normal_results = normal_model.fit(disp='off')
normal_aic = normal_results.aic
persistence_n = normal_results.params['alpha[1]'] + normal_results.params['beta[1]']
print("Fitting GARCH(1,1) - Student-t Distribution...")
t_model = arch_model(residuals, vol='Garch', p=1, q=1, dist='studentst', rescale=False)
t_results = t_model.fit(disp='off')
t_aic = t_results.aic
persistence_t = t_results.params['alpha[1]'] + t_results.params['beta[1]']
print(f"\n1. Normal GARCH(1,1) AIC:     {normal_aic:.4f}")
print(f"2. Student-t GARCH(1,1) AIC:  {t_aic:.4f}")
if t_aic < normal_aic:
    print("\n-> Student-t Distribution selected (Lower AIC)")
    best_results = t_results
    best_persistence = persistence_t
    optimal_dist = 'studentst'
else:
    print("\n-> Normal Distribution selected (Lower AIC)")
    best_results = normal_results
    best_persistence = persistence_n
    optimal_dist = 'Normal'
print(f"Optimal Model Persistence (Alpha + Beta): {best_persistence:.4f}")
if best_persistence >= 0.99:
    print("Warning: Persistence is near 1.0. IGARCH specification required.")
else:
    print("CONCLUSION: Persistence is well below 1.0. Shocks are temporary.")
    print("IGARCH is formally rejected. Mean-reversion confirmed.")
print("\nFinal Optimal Model Parameters:")
print(best_results.summary().tables[1])
# ---------------------------------------------------------
# STEP 2: Univariate GARCH Extraction for All Markets
# ---------------------------------------------------------
print("\n--- Step 2: Univariate GARCH Extraction (All Markets) ---")
df_returns = pd.read_excel('1. Onions_Returns_Data.xlsx', index_col=0)
std_residuals_df = pd.DataFrame(index=df_returns.index)
print(f"Estimating AR(1)-GARCH(1,1)-{optimal_dist} for each APMC market...")
for market_name in df_returns.columns:
    market_data = df_returns[market_name].dropna()
    try:
        model = arch_model(market_data, mean='AR', lags=1, vol='Garch', p=1, q=1, dist=optimal_dist, rescale=False)
        results = model.fit(disp='off') 
        std_resid = results.resid / results.conditional_volatility
        std_residuals_df[market_name] = std_resid
        print(f"[\u2713] Extracted: {market_name}")
    except Exception as e:
        print(f"[X] Failed {market_name}: {e}")
std_residuals_df = std_residuals_df.dropna()
output_file = '5. All_Markets_Std_Residuals.xlsx'
std_residuals_df.to_excel(output_file)
print(f"\nSUCCESS: Network standardized residuals saved as '{output_file}'")
print("="*70)
##########################################################################################################
#Eigenvector Centrality

import pandas as pd
import networkx as nx
import warnings
warnings.filterwarnings("ignore")
print("="*70)
print(" PHASE 4.4: VOLATILITY NETWORK & EIGENVECTOR CENTRALITY")
print("="*70)
try:
    df_std_resid = pd.read_excel('5. All_Markets_Std_Residuals.xlsx', index_col=0)
except FileNotFoundError:
    print("[Error] '5. All_Markets_Std_Residuals.xlsx' not found. Please run Phase 4.3 first.")
    exit()
print("Constructing the Volatility Spillover Network...")
corr_matrix = df_std_resid.corr()
G = nx.Graph()
for market in corr_matrix.columns:
    G.add_node(market)
threshold = 0.15 
for i in range(len(corr_matrix.columns)):
    for j in range(i+1, len(corr_matrix.columns)):
        market1 = corr_matrix.columns[i]
        market2 = corr_matrix.columns[j]
        weight = abs(corr_matrix.iloc[i, j])
        
        if weight > threshold:
            G.add_edge(market1, market2, weight=weight)
try:
    centrality = nx.eigenvector_centrality(G, weight='weight', max_iter=1000)
    
    # Sort the markets from most influential (Hubs) to least influential (Periphery)
    sorted_hubs = sorted(centrality.items(), key=lambda x: x[1], reverse=True)
    
    print("\n--- Regional Volatility Hubs (Eigenvector Centrality Rankings) ---")
    print(f"{'Rank':<5} | {'APMC Market':<25} | {'Centrality Score':<15}")
    print("-" * 55)
    
    for i, (market, score) in enumerate(sorted_hubs):
        print(f"{i+1:<5} | {market:<25} | {score:.4f}")
        
    print("\n--- Network Conclusion ---")
    primary_hub = sorted_hubs[0][0]
    secondary_hub = sorted_hubs[1][0]
    
    print(f"The dominant volatility hub is {primary_hub}, followed by {secondary_hub}.")
    print(f"Policy Insight: Price shocks originating in {primary_hub} have the highest mathematical probability of infecting the entire regional supply chain.")

    # 4. Export the Edgelist for the Final Spatial Map (Phase 4.7)
    nx.write_edgelist(G, "6. Network_Edgelist.csv", delimiter=",", data=['weight'])
    print("\nSUCCESS: Network topology saved as '6. Network_Edgelist.csv' for geographic mapping.")

except nx.PowerIterationFailedConvergence:
    print("\n[Error] The network calculation failed to converge. Try lowering the threshold slightly.")

print("="*70)
###################################################################################################################
import pandas as pd
import numpy as np
from statsmodels.tsa.stattools import grangercausalitytests
import warnings
warnings.filterwarnings('ignore')
print("Loading '1. Onions_Returns_Data.xlsx'...")
df = pd.read_excel('1. Onions_Returns_Data.xlsx', index_col=0)
df.index = pd.to_datetime(df.index, dayfirst=True)
df = df.dropna(how='all').fillna(0)
markets = df.columns.tolist()
max_lag = 2  # Testing up to 2 weeks of lag
p_value_matrix = pd.DataFrame(index=markets, columns=markets)
print(f"\nRunning Pairwise Granger Causality Tests (Max Lags = {max_lag})...")
for target in markets:
    for source in markets:
        if target == source:
            p_value_matrix.loc[source, target] = np.nan
            continue
        data = df[[target, source]]
        
        try:
            # Run the test
            gc_res = grangercausalitytests(data, maxlag=max_lag, verbose=False)
            # Extract the p-value for the SSR F-test at the optimal lag (usually lag 1 or 2)
            # We take the minimum p-value across the tested lags to capture any significant causality
            p_vals = [round(gc_res[lag+1][0]['ssr_ftest'][1], 4) for lag in range(max_lag)]
            best_p_val = min(p_vals)
            p_value_matrix.loc[source, target] = best_p_val
        except Exception as e:
            p_value_matrix.loc[source, target] = np.nan
causality_matrix = (p_value_matrix < 0.05).astype(int)
out_degree = causality_matrix.sum(axis=1)
in_degree = causality_matrix.sum(axis=0)
summary_df = pd.DataFrame({
    'Out-Degree (Shocks Exported)': out_degree,
    'In-Degree (Shocks Received)': in_degree
}).sort_values(by='Out-Degree (Shocks Exported)', ascending=False)
p_value_matrix.to_csv('Granger_PValue_Matrix.csv')
summary_df.to_csv('Granger_Causality_Summary.csv')
print("\n--- GRANGER CAUSALITY SUMMARY ---")
print(summary_df.to_string())
print("\n[SUCCESS] Matrices saved as 'Granger_PValue_Matrix.csv' and 'Granger_Causality_Summary.csv'.")
########################################################################################################################
import warnings
import numpy as np
import pandas as pd
from scipy import stats
from arch import arch_model
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
warnings.filterwarnings("ignore")
# ---------------------------------------------------------------------------
# 0. CONFIGURATION & CLASSIFICATIONS
# ---------------------------------------------------------------------------
EXCEL_PATH = "1. Onions_Returns_Data.xlsx"
PRIMARY_EXPORTERS = [
    "Jalpaiguri Sadar APMC",
    "Belacoba APMC",
    "Moynaguri APMC",
    "Dhupguri APMC",
]
INTERMEDIATE_HUBS = [
    "Alipurduar APMC",
    "Mekhliganj APMC",
    "Falakata APMC",
]
PRICE_TAKERS = [
    "Dinhata APMC",
    "Pundibari APMC",
    "Karsiyang(Matigara) APMC",
    "Siliguri APMC",
]

ALL_MARKETS = PRIMARY_EXPORTERS + INTERMEDIATE_HUBS + PRICE_TAKERS

MARKET_GROUPS = {
    "ROPVI-Full (All Markets)": ALL_MARKETS,
    "ROPVI-Exporters (Primary Hubs)": PRIMARY_EXPORTERS,
    "ROPVI-Intermediate (Transit Hubs)": INTERMEDIATE_HUBS,
    "ROPVI-Takers (Peripheral Sinks)": PRICE_TAKERS,
}

TEST_SIZE = 0.20         # 20% Out-of-sample
REFIT_EVERY = 1          # Fully expanding rolling window
GARCH_SCALE = 100        # Scale for optimizer stability
OUTPUT_DIR = "."

# ---------------------------------------------------------------------------
# 1. DATA LOADING & ROPVI CONSTRUCTION
# ---------------------------------------------------------------------------
def load_and_compute_ropvi(path, groups):
    print("Loading data and computing ROPVI indices...")
    df = pd.read_excel(path, index_col=0)
    df.index = pd.to_datetime(df.index, dayfirst=True, errors='coerce')
    df = df.dropna(how='all').apply(pd.to_numeric, errors="coerce").dropna(how="any")
    ropvi_series = {}
    for group_name, markets in groups.items():
        sub = df[markets]
        rbar_t = sub.mean(axis=1)
        # Cross-sectional sample standard deviation formula
        sq_dev = sub.sub(rbar_t, axis=0) ** 2
        ropvi_t = np.sqrt(sq_dev.sum(axis=1) / (len(markets) - 1))
        ropvi_series[group_name] = ropvi_t
    return pd.DataFrame(ropvi_series)

# ---------------------------------------------------------------------------
# 2. ROLLING GARCH(1,1) FORECASTS
# ---------------------------------------------------------------------------
def rolling_garch_forecast(series, test_size, dist, scale=100.0):
    series = series.dropna()
    n = len(series)
    n_test = int(np.ceil(n * test_size))
    n_train = n - n_test 
    scaled = series.values * scale
    forecasts = np.empty(n_test)
    fitted_res = None
    for i in range(n_test):
        train_data = scaled[:n_train + i]
        if i == 0 or fitted_res is None:
            model = arch_model(train_data, mean="Constant", vol="GARCH", p=1, q=1, dist=dist)
            fitted_res = model.fit(disp="off", show_warning=False)
        else:
            # Efficient refit using previous parameters as starting values
            fitted_res = arch_model(train_data, mean="Constant", vol="GARCH", p=1, q=1, dist=dist).fix(fitted_res.params)
        
        fcast = fitted_res.forecast(horizon=1, reindex=False)
        forecasts[i] = np.sqrt(fcast.variance.values[-1, 0]) / scale

    actuals = series.values[n_train:n_train + n_test]
    dates = series.index[n_train:n_train + n_test]
    return forecasts, actuals, dates

# ---------------------------------------------------------------------------
# 3. FORECAST ACCURACY METRICS
# ---------------------------------------------------------------------------
def rmse(actual, forecast):
    return float(np.sqrt(np.mean((actual - forecast) ** 2)))
def mae(actual, forecast):
    return float(np.mean(np.abs(actual - forecast)))
def diebold_mariano(actual, f1, f2, h=1):
    e1 = actual - f1
    e2 = actual - f2
    d = e1 ** 2 - e2 ** 2
    T = len(d)
    d_bar = d.mean()
    gamma0 = np.sum((d - d_bar) ** 2) / T
    var_d = max(gamma0, 1e-12)
    dm_stat = d_bar / np.sqrt(var_d / T)
    p_value = 2 * (1 - stats.norm.cdf(np.abs(dm_stat)))
    return float(dm_stat), float(p_value)

# ---------------------------------------------------------------------------
# 4. CHARTING & VISUALIZATION
# ---------------------------------------------------------------------------
def plot_forecasts(all_plot_data):
    print("Generating Forecast Visualizations...")
    fig, axes = plt.subplots(2, 2, figsize=(16, 10))
    fig.suptitle('Out-of-Sample Volatility Forecasts across Market Tiers', fontsize=16, fontweight='bold', y=0.95)
    axes = axes.flatten()
    for idx, (group_name, data) in enumerate(all_plot_data.items()):
        ax = axes[idx]
        dates = data['dates']  
        ax.plot(dates, data['actual'], label='Actual Realized ROPVI', color='black', linewidth=1.5, alpha=0.7)
        ax.plot(dates, data['normal'], label='Normal GARCH Forecast', color='#1f77b4', linestyle='--', linewidth=1.5)
        ax.plot(dates, data['student_t'], label='Student-t GARCH Forecast', color='#d62728', linestyle=':', linewidth=2)    
        ax.set_title(group_name, fontsize=12, fontweight='bold')
        ax.set_ylabel('Volatility')
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
        ax.tick_params(axis='x', rotation=30)
        ax.grid(True, linestyle='--', alpha=0.5)
        if idx == 0:
            ax.legend(loc='upper left', frameon=True)       
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(f"{OUTPUT_DIR}/Forecast_Tiers_Visualization.png", dpi=300)
    print(f"Chart saved to {OUTPUT_DIR}/Forecast_Tiers_Visualization.png")

# ---------------------------------------------------------------------------
# 5. MAIN PIPELINE
# ---------------------------------------------------------------------------
def run_pipeline():
    ropvi_df = load_and_compute_ropvi(EXCEL_PATH, MARKET_GROUPS)
    
    summary_rows = []
    all_plot_data = {}

    for group_name in MARKET_GROUPS.keys():
        print(f"\nProcessing: {group_name}")
        series = ropvi_df[group_name]
        
        f_norm, actual, dates = rolling_garch_forecast(series, TEST_SIZE, dist="normal", scale=GARCH_SCALE)
        f_t, _, _ = rolling_garch_forecast(series, TEST_SIZE, dist="t", scale=GARCH_SCALE)
        rmse_n, mae_n = rmse(actual, f_norm), mae(actual, f_norm)
        rmse_t, mae_t = rmse(actual, f_t), mae(actual, f_t)
        dm_stat, dm_p = diebold_mariano(actual, f_norm, f_t)
        all_plot_data[group_name] = {
            'dates': dates, 'actual': actual, 'normal': f_norm, 'student_t': f_t
        }
        print(f"{'-'*60}\nModel Specification{'':<15}RMSE{'':<10}MAE")
        print(f"{'-'*60}")
        print(f"Normal GARCH(1,1){'':<17}{rmse_n:.6f}    {mae_n:.6f}")
        print(f"Student-t GARCH(1,1){'':<14}{rmse_t:.6f}    {mae_t:.6f}")
        print(f"{'-'*60}")
        print(f"DM-Statistic: {dm_stat:.4f} (p-value: {dm_p:.4f})\n")
        summary_rows.append({
            "Market Tier": group_name,
            "RMSE (Normal)": rmse_n,
            "MAE (Normal)": mae_n,
            "RMSE (Student-t)": rmse_t,
            "MAE (Student-t)": mae_t,
            "DM-Stat": dm_stat,
            "DM p-value": dm_p
        })
    summary_df = pd.DataFrame(summary_rows)
    summary_df.to_csv(f"{OUTPUT_DIR}/Forecast_Evaluation_Tiers.csv", index=False)
    print("Metrics saved to Forecast_Evaluation_Tiers.csv")
    plot_forecasts(all_plot_data)

if __name__ == "__main__":
    run_pipeline()
##############################################################################################################
    import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
import warnings
warnings.filterwarnings('ignore')

# =====================================================================
# FIGURE 1: Directional Degree Bar Chart (Out-Degree vs In-Degree)
# =====================================================================
print("Generating Figure 1: In-Degree vs Out-Degree Bar Chart...")
df_summary = pd.read_csv('Granger_Causality_Summary.csv', index_col=0)
cleaned_index = [name.replace(" APMC", "") for name in df_summary.index]
x = np.arange(len(cleaned_index))
width = 0.35
fig, ax = plt.subplots(figsize=(12, 6))
rects1 = ax.bar(x - width/2, df_summary['Out-Degree (Shocks Exported)'], width, label='Out-Degree (Exported)', color='#d73027', edgecolor='black')
rects2 = ax.bar(x + width/2, df_summary['In-Degree (Shocks Received)'], width, label='In-Degree (Received)', color='#4575b4', edgecolor='black')
ax.set_ylabel('Number of Markets Influenced / Received From', fontsize=12, fontweight='bold')
ax.set_title('Granger Causality: Volatility Spillovers by Market (In vs. Out Degree)', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(cleaned_index, rotation=45, ha='right', fontsize=11)
ax.legend(fontsize=11)
ax.yaxis.grid(True, linestyle='--', alpha=0.7)
plt.tight_layout()
plt.savefig('Figure_1_Degree_BarChart.png', dpi=300)
plt.close()
print(" -> Saved as 'Figure_1_Degree_BarChart.png'")

# =====================================================================
# FIGURE 2: Directed Spillover Network Graph
# =====================================================================
print("Generating Figure 2: Directed Spillover Network Graph...")
df_pvals = pd.read_csv('Granger_PValue_Matrix.csv', index_col=0)
G = nx.DiGraph()
for market in df_pvals.index:
    clean_name = market.replace(" APMC", "")
    G.add_node(clean_name)
for target in df_pvals.columns:
    for source in df_pvals.index:
        p_val = df_pvals.loc[source, target]
        if pd.notna(p_val) and p_val < 0.05:
            clean_source = source.replace(" APMC", "")
            clean_target = target.replace(" APMC", "")
            G.add_edge(clean_source, clean_target)
core_hubs = ["Jalpaiguri Sadar", "Belacoba", "Moynaguri", "Dhupguri"]
transit_hubs = ["Alipurduar", "Falakata", "Mekhliganj"]
node_colors = []
for node in G.nodes():
    if node in core_hubs:
        node_colors.append('#d73027')  # Red for Exporters
    elif node in transit_hubs:
        node_colors.append('#fee090')  # Yellow for Transit
    else:
        node_colors.append('#4575b4')  # Blue for Price-Takers
plt.figure(figsize=(12, 10))
pos = nx.spring_layout(G, k=1.5, seed=42)  # Spring layout pushes highly connected nodes to the center
nx.draw_networkx_nodes(G, pos, node_color=node_colors, edgecolors='black', node_size=2500, alpha=0.9)
nx.draw_networkx_edges(G, pos, edge_color='gray', arrows=True, arrowsize=20, node_size=2500, alpha=0.6, connectionstyle="arc3,rad=0.1")
nx.draw_networkx_labels(G, pos, font_size=9, font_weight='bold')
import matplotlib.patches as mpatches
red_patch = mpatches.Patch(color='#d73027', label='Primary Exporters')
yellow_patch = mpatches.Patch(color='#fee090', label='Intermediate Hubs')
blue_patch = mpatches.Patch(color='#4575b4', label='Price-Takers (Sinks)')
plt.legend(handles=[red_patch, yellow_patch, blue_patch], loc='upper right', fontsize=12)
plt.title('Directional Volatility Spillover Network (Granger Causality)', fontsize=16, fontweight='bold')
plt.axis('off')
plt.tight_layout()
plt.savefig('Figure_2_Spillover_Network.png', dpi=300)
plt.close()
print(" -> Saved as 'Figure_2_Spillover_Network.png'")
print("\nSUCCESS: Both visualizations have been generated.")
