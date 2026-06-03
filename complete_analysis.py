import pandas as pd
import numpy as np
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import IterativeImputer
from sklearn.linear_model import BayesianRidge
import warnings
warnings.filterwarnings('ignore')

df = pd.read_excel('1. Clean_Data_without_removing_market.xlsx') 

if 'Sl. No.' in df.columns:
    df.drop(columns=['Sl. No.'], inplace=True)

df['Dates'] = pd.to_datetime(df['Dates'], format='%d-%m-%Y')
df.set_index('Dates', inplace=True)

df_weekly = df.resample('W').mean()

#======================================================================
# Drop Bad Markets
missing_percentages = df_weekly.isnull().sum() / len(df_weekly) * 100

print("Missing Data Percentage per Market")
print(missing_percentages.round(2).astype(str) + '%')
print("-" * 40)

#drop if more than 35% of the data is missing
THRESHOLD = 35.0

good_markets = missing_percentages[missing_percentages <= THRESHOLD].index
bad_markets = missing_percentages[missing_percentages > THRESHOLD].index

print(f"\nDropping {len(bad_markets)} markets due to >{THRESHOLD}% missing data:")
for mkt in bad_markets:
    print(f" - Dropped: {mkt}")

df_weekly_filtered = df_weekly[good_markets]
df_weekly_filtered = df_weekly_filtered.interpolate(method='time', limit=2)
#============================================================================

#MICE Imputation
print("\nApplying Machine Learning Imputation for remaining healthy markets...")
imputer = IterativeImputer(estimator=BayesianRidge(), random_state=42, max_iter=10)

imputed_data = imputer.fit_transform(df_weekly_filtered)

df_final = pd.DataFrame(imputed_data, columns=df_weekly_filtered.columns, index=df_weekly_filtered.index)

multi_cols = []
for col in df_final.columns:
    if " - " in col:
        district, market = col.split(" - ", 1)
        multi_cols.append((district, market))
    else:
        multi_cols.append(("Unknown", col))

df_final.columns = pd.MultiIndex.from_tuples(multi_cols, names=['District', 'Market'])
df_final = df_final.round(2)
df_final.index = df_final.index.strftime('%d-%m-%Y')
df_final.index.name = 'Dates'
df_final.to_excel('2. Final_Onion_Data.xlsx')
print("\nProcess Complete! File saved as 'Final_Onion_Data.xlsx'")

#==============================================================================
#Log Return Transformation
df = pd.read_excel('2. Final_Onion_Data.xlsx', skiprows=2)
df = df.iloc[1:].reset_index(drop=True)
df.rename(columns={df.columns[0]: 'Date'}, inplace=True)
market_columns = df.columns[1:]
returns_df = df.copy()
for col in market_columns:
    # Ensure numeric types
    df[col] = pd.to_numeric(df[col], errors='coerce')
    # Calculate Log Returns
    returns_df[col] = np.log(df[col]) - np.log(df[col].shift(1))

returns_df = returns_df.dropna().reset_index(drop=True)

returns_df.to_excel('3. Onions_Returns_Data.xlsx', index=False)

print("Log return transformation completed.")
#===============================================================================
#ROPVI Index Construction
df_returns = pd.read_excel('3. Onions_Returns_Data.xlsx', index_col=0)
ropvi_series = df_returns.mean(axis=1)
ropvi_df = ropvi_series.to_frame(name='ROPVI_11_markets')
print("Successfully Calculated ROPVI of 11 markets")
print(ropvi_df.head())
ropvi_df.to_excel('4. ROPVI_All_Final_Index.xlsx')
print("\nSuccess! Check folder of 'ROPVI_Final_Index.xlsx'")
#===============================================================================
#Plot Graph comparison between ROPVI Vs Individual markets
import pandas as pd
import matplotlib.pyplot as plt

log_returns_df = pd.read_excel('Markets_for_Comparison.xlsx')
ropvi_df = pd.read_excel('ROPVI_Final_Index.xlsx')

log_returns_df['Date'] = pd.to_datetime(log_returns_df['Date'], format='%d-%m-%Y')
ropvi_df['Date'] = pd.to_datetime(ropvi_df['Date'], format='%d-%m-%Y')

merged_df = pd.merge(log_returns_df, ropvi_df, on='Date')

market_columns = [col for col in log_returns_df.columns if col != 'Date']

for market in market_columns:
    plt.figure(figsize=(12, 6))
    
    plt.plot(merged_df['Date'], merged_df[market], label=f'{market} Log Return', alpha=0.7)
    
    plt.plot(merged_df['Date'], merged_df['ROPVI'], label='ROPVI', color='black', linewidth=1.5, linestyle='--')
    
    plt.title(f'Market Comparison: {market} vs ROPVI')
    plt.xlabel('Date (Weeks)')
    plt.ylabel('Value')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    
    clean_market_name = market.replace('(', '').replace(')', '').replace(' ', '_')
    plt.savefig(f'Comparison_{clean_market_name}_vs_ROPVI.png')
    plt.close()

print(f"Generated comparison plots for {len(market_columns)} markets.")
import pandas as pd
log_returns_df = pd.read_excel('Markets_for_Comparison.xlsx')
ropvi_df = pd.read_excel('ROPVI_Final_Index.xlsx')

log_returns_df['Date'] = pd.to_datetime(log_returns_df['Date'], format='%d-%m-%Y')
ropvi_df['Date'] = pd.to_datetime(ropvi_df['Date'], format='%d-%m-%Y')

merged_df = pd.merge(log_returns_df, ropvi_df, on='Date')

market_columns = [col for col in log_returns_df.columns if col != 'Date']
correlations = merged_df[market_columns].corrwith(merged_df['ROPVI'])

correlation_results = correlations.reset_index()
correlation_results.columns = ['Market', 'Correlation_with_ROPVI']

correlation_results = correlation_results.sort_values(by='Correlation_with_ROPVI', ascending=False)

print("Correlation between Market Log Returns and ROPVI:")
print(correlation_results)
#===================================================================================================
#ADF_Test
import pandas as pd
from statsmodels.tsa.stattools import adfuller

df = pd.read_excel('ROPVI_Final_Index.xlsx', index_col=0)

ropvi_series = df['ROPVI'].dropna()

print("Running Augmented Dickey-Fuller Test on ROPVI")

adf_result = adfuller(ropvi_series, autolag='AIC')

adf_statistic = adf_result[0]
p_value = adf_result[1]
critical_values = adf_result[4]

print(f"ADF Statistic: {adf_statistic:.4f}")
print(f"p-value: {p_value:.4f}")
print("Critical Values:")
for key, value in critical_values.items():
    print(f"   {key}: {value:.4f}")
#=============================================================
#ARIMA_Filter

import pandas as pd
import numpy as np
from statsmodels.tsa.arima.model import ARIMA
import warnings

warnings.filterwarnings("ignore")

print("--- Starting ARMA Mean Filtration ---")

df = pd.read_excel('ROPVI_Final_Index.xlsx', index_col=0)
ropvi = df['ROPVI'].dropna()

best_aic = np.inf
best_order = None
best_model_results = None

print("Scanning for optimal (p,q) lags based on AIC...")
for p in range(4):
    for q in range(4):
        if p == 0 and q == 0:
            continue
        try:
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
residuals_df.to_excel('8. ROPVI_Filtered_Residuals.xlsx')

print("\n--- Success ---")
print("The pure price shocks have been extracted.")
print("File saved as: 'ROPVI_Filtered_Residuals.xlsx'")
print("\nModel Summary:")
print(best_model_results.summary().tables[1])
#===========================================================================
#LM_Test

import pandas as pd
from statsmodels.stats.diagnostic import het_arch

df = pd.read_excel('8. ROPVI_Filtered_Residuals.xlsx', index_col=0)
residuals = df['Residuals_eps_t'].dropna()

lm_test = het_arch(residuals, nlags=4)

lm_statistic = lm_test[0]
lm_p_value = lm_test[1]
f_statistic = lm_test[2]
f_p_value = lm_test[3]

print(f"Lagrange Multiplier (LM) Statistic: {lm_statistic:.4f}")
print(f"p-value (LM Test): {lm_p_value:.4f}")
print(f"F-Statistic: {f_statistic:.4f}")
print(f"p-value (F-Test): {f_p_value:.4f}")

#===================================================================
#Asymmetric_GATE

import pandas as pd
import numpy as np
from arch import arch_model
import statsmodels.api as sm
import warnings

warnings.filterwarnings("ignore")

print("--- Phase 2: Pre-Estimation Diagnostics & The Asymmetry Gate ---")

df = pd.read_excel('8. ROPVI_Filtered_Residuals.xlsx', index_col=0)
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

#===============================================================================================
#Volatility Model Estimation (Normal vs. Student-t
import pandas as pd
from arch import arch_model
import warnings

warnings.filterwarnings("ignore")

print("Volatility Model Estimation (Normal vs. Student-t)")

df = pd.read_excel('8. ROPVI_Filtered_Residuals.xlsx', index_col=0)
residuals = df['Residuals_eps_t'].dropna()

print("\nFitting GARCH(1,1) - Normal Distribution...")
normal_model = arch_model(residuals, vol='Garch', p=1, q=1, dist='Normal', rescale=False)
normal_results = normal_model.fit(disp='off')
normal_aic = normal_results.aic

alpha_n = normal_results.params['alpha[1]']
beta_n = normal_results.params['beta[1]']
persistence_n = alpha_n + beta_n

print("Fitting GARCH(1,1) - Student-t Distribution...")
t_model = arch_model(residuals, vol='Garch', p=1, q=1, dist='studentst', rescale=False)
t_results = t_model.fit(disp='off')
t_aic = t_results.aic

alpha_t = t_results.params['alpha[1]']
beta_t = t_results.params['beta[1]']
persistence_t = alpha_t + beta_t


print(f"1. Normal GARCH(1,1) AIC:     {normal_aic:.4f}")
print(f"2. Student-t GARCH(1,1) AIC:  {t_aic:.4f}")

if t_aic < normal_aic:
    print("Student-t Distribution (Lower AIC)")
    best_results = t_results
    best_persistence = persistence_t
else:
    print("Normal Distribution (Lower AIC)")
    best_results = normal_results
    best_persistence = persistence_n

print(f"Optimal Model Persistence (Alpha + Beta): {best_persistence:.4f}")

if best_persistence >= 0.99:
    print("Warning: Persistence is near 1.0. IGARCH specification required.")
else:
    print("Persistence is well below 1.0. Shocks are temporary.")
    print("IGARCH is formally rejected. Mean-reversion confirmed.")

print("\n Final Optimal Model Parameters")
print(best_results.summary().tables[1])
#All_Markets_Std_Residuals
import pandas as pd
from arch import arch_model
import warnings

warnings.filterwarnings("ignore")

print("--- Phase 4, Step 1: Univariate GARCH-t Extraction ---")

#===========================================================================
# 1. Load the Individual Market Log Returns
try:
    df_returns = pd.read_excel('Markets_for_Comparison.xlsx', index_col=0)
except FileNotFoundError:
    print("\n[Error] Could not find 'Markets_for_Comparison.xlsx'.")
    print("Please check the file name and make sure it is in the same folder as this script.")
    exit()

std_residuals_df = pd.DataFrame(index=df_returns.index)

print("\nEstimating AR(1) - Student-t GARCH(1,1) for each APMC market...")

for market_name in df_returns.columns:
    
    market_data = df_returns[market_name].dropna()
    
    try:
       
        model = arch_model(market_data, mean='AR', lags=1, vol='Garch', p=1, q=1, dist='studentst', rescale=False)
        results = model.fit(disp='off') 
    
        std_resid = results.resid / results.conditional_volatility
        
        std_residuals_df[market_name] = std_resid
        
        print(f"[\u2713] Successfully extracted standardized residuals for: {market_name}")
        
    except Exception as e:
        print(f"[X] Could not process {market_name}. Error: {e}")
std_residuals_df = std_residuals_df.dropna()
std_residuals_df.to_excel('12. All_Markets_Std_Residuals.xlsx')
print("\n--- Success! ---")
print("All univariate models estimated and standardized.")
print("File saved as: 'All_Markets_Std_Residuals.xlsx'")

#=================================================================================================================
#Volatility Network Mapping
import pandas as pd
import numpy as np
import networkx as nx
import warnings

warnings.filterwarnings("ignore")

print("--- Phase 4: Volatility Network Mapping ---")

try:
    df = pd.read_excel('12. All_Markets_Std_Residuals.xlsx', index_col=0)
except FileNotFoundError:
    print("\n[Error] Could not find 'All_Markets_Std_Residuals.xlsx'.")
    exit()

corr_matrix = df.corr()

G = nx.Graph()

for market in corr_matrix.columns:
    G.add_node(market)

threshold = 0.15
for i in range(len(corr_matrix.columns)):
    for j in range(i+1, len(corr_matrix.columns)):
        market1 = corr_matrix.columns[i]
        market2 = corr_matrix.columns[j]
        weight = corr_matrix.iloc[i, j]
        
        if abs(weight) > threshold:
            G.add_edge(market1, market2, weight=abs(weight))

try:
    centrality = nx.eigenvector_centrality(G, weight='weight', max_iter=1000)
    
    sorted_hubs = sorted(centrality.items(), key=lambda x: x[1], reverse=True)
    
    print("\n--- Regional Volatility Hubs (Eigenvector Centrality) ---")
    for i, (market, score) in enumerate(sorted_hubs):
        print(f"{i+1}. {market}: {score:.4f}")
        
    print("\n--- Network Conclusion ---")
    hub = sorted_hubs[0][0]
    print(f"The dominant volatility hub is {hub}.")
    print(f"Policy Insight: Shocks originating in {hub} have the highest probability of spilling over and infecting the entire regional supply chain.")

except Exception as e:
    print(f"Network calculation error: {e}")

#========================================================================================================================================================
#Predictive and the Forecasting Paradox
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from arch import arch_model
from sklearn.metrics import mean_squared_error, mean_absolute_error
import statsmodels.api as sm
import warnings

warnings.filterwarnings('ignore')

print("Loading ROPVI-Core Filtered Residuals...")
df = pd.read_excel('ROPVI_Core_Filtered_Residuals.xlsx', index_col=0)
df = df.dropna()
residuals = df['Residuals_eps_t'] * 100
forecast_horizon = 52
total_obs = len(residuals)
train_size = total_obs - forecast_horizon

preds_norm_list = []
preds_t_list = []
actual_var_list = []

print(f"Executing 52-week rolling forecast race. Please wait...")

for i in range(forecast_horizon):
    train_data = residuals.iloc[:train_size + i]
    
    mod_norm = arch_model(train_data, mean='Zero', vol='Garch', p=1, q=1, dist='Normal')
    res_norm = mod_norm.fit(disp='off')
    v_norm = res_norm.forecast(horizon=1, align='origin').variance.iloc[-1, 0]
    preds_norm_list.append(v_norm)
    
    mod_t = arch_model(train_data, mean='Zero', vol='Garch', p=1, q=1, dist='StudentsT')
    res_t = mod_t.fit(disp='off')
    v_t = res_t.forecast(horizon=1, align='origin').variance.iloc[-1, 0]
    preds_t_list.append(v_t)
    
    actual_var_list.append(residuals.iloc[train_size + i] ** 2)

actuals = np.array(actual_var_list) / 10000
preds_norm = np.array(preds_norm_list) / 10000
preds_t = np.array(preds_t_list) / 10000
rmse_n = np.sqrt(mean_squared_error(actuals, preds_norm))
mae_n = mean_absolute_error(actuals, preds_norm)

rmse_t = np.sqrt(mean_squared_error(actuals, preds_t))
mae_t = mean_absolute_error(actuals, preds_t)
def run_dm_test(actual, p1, p2):
    # Loss differential (Squared Error Loss)
    d = (actual - p1)**2 - (actual - p2)**2
    # Regression with Newey-West (HAC) robust errors
    X = np.ones(len(d))
    dm_results = sm.OLS(d, X).fit(cov_type='HAC', cov_kwds={'maxlags': 1})
    return dm_results.tvalues[0], dm_results.pvalues[0]

dm_stat, p_val = run_dm_test(actuals, preds_norm, preds_t)

print("\n" + "="*65)
print("   ROPVI-CORE FINAL ECONOMETRIC REPORT (OUT-OF-SAMPLE)")
print("="*65)
print(f"{'Model Spec':<25} | {'RMSE':<10} | {'MAE':<10}")
print("-" * 65)
print(f"{'Normal GARCH(1,1)':<25} | {rmse_n:.6f}   | {mae_n:.6f}")
print(f"{'Student-t GARCH(1,1)':<25} | {rmse_t:.6f}   | {mae_t:.6f}")
print("-" * 65)
print(f"Diebold-Mariano Stat: {dm_stat:.4f}")
print(f"DM Test P-Value:      {p_val:.4f}")
print("="*65)

if p_val < 0.05:
    winner = "Normal" if rmse_n < rmse_t else "Student-t"
    print(f"CONCLUSION: Statistically significant difference. Winner: {winner}")
else:
    print("CONCLUSION: No statistically significant difference in accuracy.")

plt.figure(figsize=(10, 6))
x = np.arange(1, forecast_horizon + 1)

plt.plot(x, actuals, color='black', label='Actual Realized Variance', linewidth=1.5)
plt.plot(x, preds_norm, color='blue', linestyle='--', label='Normal GARCH Forecast', linewidth=1.5)
plt.plot(x, preds_t, color='red', linestyle=':', label='Student-t GARCH Forecast', linewidth=1.5)
plt.xlabel('Forecasting Horizon (Weeks)')
plt.ylabel('Conditional Variance')
plt.legend(loc='upper left')
plt.grid(True, linestyle=':', alpha=0.6)
plt.tight_layout()

plt.savefig('ROPVI_Core_Final_Comparison.png', dpi=300)
print("\nSuccess! Final chart saved as 'ROPVI_Core_Final_Comparison.png'")

#==================================================================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from arch import arch_model
from sklearn.metrics import mean_squared_error, mean_absolute_error
import statsmodels.api as sm
import warnings
warnings.filterwarnings('ignore')
print("Loading ROPVI_Filtered_Residuals...")
df = pd.read_excel('8. ROPVI_Filtered_Residuals.xlsx', index_col=0)
df = df.dropna()
residuals = df['Residuals_eps_t'] * 100

# 52-WEEK ROLLING FORECAST SETUP
# =====================================================================
forecast_horizon = 52
total_obs = len(residuals)
train_size = total_obs - forecast_horizon

preds_norm_list = []
preds_t_list = []
actual_var_list = []

print(f"Executing 52-week rolling forecast race. Please wait...")

# ROLLING FORECAST LOOP (Normal vs. Student-t)
# =====================================================================
for i in range(forecast_horizon):
    train_data = residuals.iloc[:train_size + i]
    
    mod_norm = arch_model(train_data, mean='Zero', vol='Garch', p=1, q=1, dist='Normal')
    res_norm = mod_norm.fit(disp='off')
    v_norm = res_norm.forecast(horizon=1, align='origin').variance.iloc[-1, 0]
    preds_norm_list.append(v_norm)
    
    mod_t = arch_model(train_data, mean='Zero', vol='Garch', p=1, q=1, dist='StudentsT')
    res_t = mod_t.fit(disp='off')
    v_t = res_t.forecast(horizon=1, align='origin').variance.iloc[-1, 0]
    preds_t_list.append(v_t)
    
    actual_var_list.append(residuals.iloc[train_size + i] ** 2)

actuals = np.array(actual_var_list) / 10000
preds_norm = np.array(preds_norm_list) / 10000
preds_t = np.array(preds_t_list) / 10000

# ERROR METRICS (RMSE & MAE)
# =====================================================================
rmse_n = np.sqrt(mean_squared_error(actuals, preds_norm))
mae_n = mean_absolute_error(actuals, preds_norm)

rmse_t = np.sqrt(mean_squared_error(actuals, preds_t))
mae_t = mean_absolute_error(actuals, preds_t)

# DIEBOLD-MARIANO (DM) TEST
# =====================================================================
def run_dm_test(actual, p1, p2):
    d = (actual - p1)**2 - (actual - p2)**2
    X = np.ones(len(d))
    dm_results = sm.OLS(d, X).fit(cov_type='HAC', cov_kwds={'maxlags': 1})
    return dm_results.tvalues[0], dm_results.pvalues[0]

dm_stat, p_val = run_dm_test(actuals, preds_norm, preds_t)

# PRINT SUMMARY REPORT
# =====================================================================
print("\n" + "="*65)
print("   ROPVI FINAL ECONOMETRIC REPORT (OUT-OF-SAMPLE)")
print("="*65)
print(f"{'Model Spec':<25} | {'RMSE':<10} | {'MAE':<10}")
print("-" * 65)
print(f"{'Normal GARCH(1,1)':<25} | {rmse_n:.6f}   | {mae_n:.6f}")
print(f"{'Student-t GARCH(1,1)':<25} | {rmse_t:.6f}   | {mae_t:.6f}")
print("-" * 65)
print(f"Diebold-Mariano Stat: {dm_stat:.4f}")
print(f"DM Test P-Value:      {p_val:.4f}")
print("="*65)

if p_val < 0.05:
    winner = "Normal" if rmse_n < rmse_t else "Student-t"
    print(f"CONCLUSION: Statistically significant difference. Winner: {winner}")
else:
    print("CONCLUSION: No statistically significant difference in accuracy.")

# CHART GENERATION
# =====================================================================
plt.figure(figsize=(10, 6))
x = np.arange(1, forecast_horizon + 1)

plt.plot(x, actuals, color='black', label='Actual Realized Variance', linewidth=1.5)
plt.plot(x, preds_norm, color='blue', linestyle='--', label='Normal GARCH Forecast', linewidth=1.5)
plt.plot(x, preds_t, color='red', linestyle=':', label='Student-t GARCH Forecast', linewidth=1.5)
plt.xlabel('Forecasting Horizon (Weeks)')
plt.ylabel('Conditional Variance')
plt.legend(loc='upper left')
plt.grid(True, linestyle=':', alpha=0.6)
plt.tight_layout()

plt.savefig('ROPVI_Final_Comparison.png', dpi=300)
print("\nSuccess! Final chart saved as 'ROPVI_Final_Comparison.png'")

#===============================================================================
#Map for APMC markets
import folium
import osmnx as ox

omitted_markets = {
    "Coochbehar - Baxirhat": [26.3333, 89.8167],
    "Coochbehar - Coochbehar": [26.3242, 89.4495],
    "Darjeeling - Darjeeling": [27.0360, 88.2627],
    "Uttar Dinajpur - Islampur": [26.2655, 88.1906],
    "Uttar Dinajpur - Raiganj": [25.6176, 88.1189]
}

included_markets = {
    "Jalpaiguri Sadar": [26.5239, 88.7195],
    "Belacoba": [26.6025, 88.5833],
    "Moynaguri": [26.5647, 88.8189],
    "Dhupguri": [26.5925, 89.0142],
    "Siliguri": [26.7271, 88.3953],
    "Karsiyang (Matigara)": [26.7400, 88.3500],
    "Alipurduar": [26.4919, 89.5275],
    "Falakata": [26.5292, 89.2025],
    "Dinhata": [26.1265, 89.4627],
    "Mekhliganj": [26.3458, 88.9169],
    "Pundibari": [26.4089, 89.4000]
}

print("Fetching West Bengal boundary from OpenStreetMap...")
wb_boundary = ox.geocode_to_gdf("West Bengal, India")

map_center = [25.5, 88.0]
m = folium.Map(location=map_center, zoom_start=6, tiles='CartoDB positron')

folium.GeoJson(
    wb_boundary,
    style_function=lambda feature: {
        'color': 'blue',         
        'weight': 4,             
        'dashArray': '5, 7',     
        'fillColor': 'blue',     
        'fillOpacity': 0.05      
    }
).add_to(m)

for name, coords in omitted_markets.items():
    folium.CircleMarker(
        location=coords, radius=6, popup=name,
        color='red', fill=True, fill_color='red', fill_opacity=0.9
    ).add_to(m)

for name, coords in included_markets.items():
    folium.CircleMarker(
        location=coords, radius=6, popup=name,
        color='green', fill=True, fill_color='green', fill_opacity=0.9
    ).add_to(m)

m.save("West_Bengal_Study_Map.html")
print("Map generated successfully! Open West_Bengal_Study_Map.html in your browser.")

#========================================================================================
#Network Markets map
import folium
import osmnx as ox

omitted_markets = {
    "Coochbehar - Baxirhat": [26.3333, 89.8167],
    "Coochbehar - Coochbehar": [26.3242, 89.4495],
    "Darjeeling - Darjeeling": [27.0360, 88.2627],
    "Uttar Dinajpur - Islampur": [26.2655, 88.1906],
    "Uttar Dinajpur - Raiganj": [25.6176, 88.1189]
}

top_markets = {
    "Jalpaiguri Sadar": [26.5239, 88.7195],
    "Belacoba": [26.6025, 88.5833],
    "Moynaguri": [26.5647, 88.8189],
    "Dhupguri": [26.5925, 89.0142]
}

other_markets = {
    "Siliguri": [26.7271, 88.3953],
    "Karsiyang (Matigara)": [26.7400, 88.3500],
    "Alipurduar": [26.4919, 89.5275],
    "Falakata": [26.5292, 89.2025],
    "Dinhata": [26.1265, 89.4627],
    "Mekhliganj": [26.3458, 88.9169],
    "Pundibari": [26.4089, 89.4000]
}

all_included_markets = {**top_markets, **other_markets}

print("Fetching West Bengal boundary from OpenStreetMap...")
wb_boundary = ox.geocode_to_gdf("West Bengal, India")

map_center = [26.3, 88.8]
m = folium.Map(location=map_center, zoom_start=8, tiles='CartoDB positron')

folium.GeoJson(
    wb_boundary,
    style_function=lambda feature: {
        'color': 'blue',         
        'weight': 3,             
        'dashArray': '5, 7',     
        'fillColor': 'blue',     
        'fillOpacity': 0.03      
    }
).add_to(m)

market_names = list(all_included_markets.keys())

for i in range(len(market_names)):
    for j in range(i + 1, len(market_names)):
        market1 = market_names[i]
        market2 = market_names[j]
        
        coord1 = all_included_markets[market1]
        coord2 = all_included_markets[market2]
        
        if market1 in top_markets and market2 in top_markets:
            folium.PolyLine(
                locations=[coord1, coord2],
                color='darkgreen',
                weight=3.5,
                opacity=0.9
            ).add_to(m)
        else:
            folium.PolyLine(
                locations=[coord1, coord2],
                color='saddlebrown',
                weight=1.0,
                opacity=0.25
            ).add_to(m)

for name, coords in omitted_markets.items():
    folium.CircleMarker(
        location=coords, radius=5, popup=name,
        color='red', fill=True, fill_color='red', fill_opacity=0.8
    ).add_to(m)

for name, coords in other_markets.items():
    folium.CircleMarker(
        location=coords, radius=6, popup=name,
        color='saddlebrown', fill=True, fill_color='saddlebrown', fill_opacity=0.6
    ).add_to(m)

for name, coords in top_markets.items():
    folium.CircleMarker(
        location=coords, radius=8, popup=name,
        color='darkgreen', fill=True, fill_color='lime', fill_opacity=1.0
    ).add_to(m)

output_file = "Network_Volatility_Map.html"
m.save(output_file)
print(f"Map generated successfully! Open {output_file} in your browser.")
#=========================================================================================
