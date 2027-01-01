# Step 1: Libraries and Settings
import contextlib
import io
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
import statsmodels.api as sm
from arch import arch_model
from scipy import stats
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.special import gammaln
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import IterativeImputer
from sklearn.linear_model import BayesianRidge
from sklearn.metrics import silhouette_score
from statsmodels.stats.diagnostic import acorr_ljungbox, het_arch
from statsmodels.stats.multitest import multipletests
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller, grangercausalitytests

warnings.filterwarnings("ignore")
pd.set_option("display.width", 250, "display.max_columns", 40)

ROOT = Path(__file__).resolve().parent
RAW_FILE = ROOT / "data" / "Clean_Data_without_removing_market.xlsx"
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)

MAX_MISSING = 0.35
MAX_INTERPOLATE = 2
IMPUTE_SEED = 42
N_TRAIN = 216
CUTOFF = 0.15
GRANGER_LAG = 2
IGARCH_LIMIT = 0.999
BREAK_DATE = "2023-04-23"
BOOTSTRAP = 1999
TRIM = 0.15
SEED = 2026

TIERS = {"Exporters": ["Belacoba", "Dhupguri", "Moynaguri", "Jalpaiguri Sadar"],
         "Intermediate": ["Alipurduar", "Mekhliganj", "Falakata"],
         "Takers": ["Karsiyang(Matigara)", "Pundibari", "Dinhata", "Siliguri"]}
TIER_OF = {m: t for t, members in TIERS.items() for m in members}


# Step 2: Common Functions
def save(table, name, index=True, digits=4):
    table.to_csv(OUT / f"{name}.csv", index=index)
    print(f"\n{name}\n{table.round(digits).to_string(index=index)}")


def fit_garch(y, dist, last_obs=None):
    model = arch_model(y, mean="AR", lags=1, vol="GARCH", p=1, q=1, dist=dist, rescale=False)
    return model.fit(disp="off", cov_type="robust", last_obs=last_obs, options={"maxiter": 3000})


def engle_ng(shocks, sigma):
    z2 = (shocks / sigma) ** 2
    lag = shocks.shift(1)
    negative = (lag < 0).astype(float)
    X = pd.DataFrame({"Sign bias": negative,
                      "Negative size": negative * lag,
                      "Positive size": (1 - negative) * lag}).iloc[1:]
    return sm.OLS(z2.iloc[1:], sm.add_constant(X)).fit()


def market_residuals(x):
    return pd.DataFrame({m: fit_garch(x[m], "t").std_resid for m in x}).dropna()


def comovement_network(z):
    C = z.corr().abs()
    G = nx.Graph()
    G.add_nodes_from(C.columns)
    for i, a in enumerate(C.columns):
        for b in C.columns[i + 1:]:
            if C.loc[a, b] > CUTOFF:
                G.add_edge(a, b, weight=C.loc[a, b])
    centrality = nx.eigenvector_centrality(G, weight="weight", max_iter=2000)
    return G, pd.Series(centrality)


def granger_network(x):
    rows = []
    with contextlib.redirect_stdout(io.StringIO()):
        for source in x:
            for target in x:
                if source != target:
                    test = grangercausalitytests(x[[target, source]], maxlag=[GRANGER_LAG])
                    rows.append([source, target, test[GRANGER_LAG][0]["ssr_ftest"][1]])
    return adjust(rows)


def adjust(rows):
    tests = pd.DataFrame(rows, columns=["Source", "Target", "p"])
    tests["Significant"], tests["p_BH"] = multipletests(tests["p"], alpha=0.05, method="fdr_bh")[:2]
    return tests


def degrees(tests, markets):
    links = tests[tests["Significant"]]
    out = links.groupby("Source").size().reindex(markets, fill_value=0)
    inn = links.groupby("Target").size().reindex(markets, fill_value=0)
    return pd.DataFrame({"Out": out, "In": inn, "Net": out - inn})


def network_table(x):
    centrality = comovement_network(market_residuals(x))[1]
    tests = granger_network(x)
    table = degrees(tests, x.columns)
    table.insert(0, "Centrality", centrality)
    table.insert(0, "Tier", pd.Series(TIER_OF))
    return table.sort_values("Centrality", ascending=False), int(tests["Significant"].sum())


def dm_hln(e1, e2):
    d = e1 ** 2 - e2 ** 2
    T = len(d)
    statistic = d.mean() / np.sqrt(d.var(ddof=0) / T) * np.sqrt((T - 1) / T)
    return statistic, 2 * stats.t.sf(abs(statistic), T - 1)


def rmse(e):
    return np.sqrt(np.mean(e ** 2))


def fixed_forecast(y, dist):
    f = fit_garch(y, dist, last_obs=N_TRAIN).forecast(horizon=1, start=N_TRAIN - 1, reindex=False)
    return np.sqrt(f.variance["h.1"].values[:-1]), f.mean["h.1"].values[:-1]


def longest_run(flags):
    best = current = 0
    for flag in flags:
        current = current + 1 if flag else 0
        best = max(best, current)
    return best


# Step 3: Load the Raw Daily Prices
raw = pd.read_excel(RAW_FILE).drop(columns=["Sl. No."])
raw["Dates"] = pd.to_datetime(raw["Dates"], format="%d-%m-%Y")
raw = raw.set_index("Dates").sort_index()
raw.columns = [c.split(" - ", 1)[-1].replace(" APMC", "") for c in raw.columns]
print(f"Daily prices: {raw.shape[0]} days, {raw.shape[1]} markets")


# Step 4: Weekly Mean Prices
weekly = raw.resample("W-SUN").mean()
missing = weekly.isna()
print(f"Weekly prices: {len(weekly)} weeks, {weekly.index[0].date()} to {weekly.index[-1].date()}")


# Step 5: Remove Markets with More than 35% Missing Weeks
MARKETS = list(weekly.columns[missing.mean() <= MAX_MISSING])
retained = weekly[MARKETS]
print(f"Removed: {', '.join(c for c in weekly if c not in MARKETS)}")
print(f"Retained: {', '.join(MARKETS)}")


# Step 6: Linear Interpolation of Up to Two Weeks in Each Gap
interpolated = retained.interpolate(method="linear", limit=MAX_INTERPOLATE)


# Step 7: MICE Imputation of the Remaining Missing Prices
imputer = IterativeImputer(estimator=BayesianRidge(), random_state=IMPUTE_SEED, max_iter=10)
prices = pd.DataFrame(imputer.fit_transform(interpolated), columns=MARKETS, index=weekly.index).round(2)
prices.to_csv(OUT / "Weekly_prices_after_imputation.csv")
filled = pd.DataFrame({"Missing weeks": retained.isna().sum(),
                       "Filled by interpolation": retained.isna().sum() - interpolated.isna().sum(),
                       "Filled by MICE": interpolated.isna().sum(),
                       "Still missing": prices.isna().sum()})
filled.loc["Total"] = filled.sum()
save(filled.rename_axis("Market"), "Imputation_summary")


# Step 8: Weekly Log Returns
np.log(prices).diff().iloc[2:].to_csv(OUT / "Weekly_log_returns.csv", float_format="%.16g")
returns = pd.read_csv(OUT / "Weekly_log_returns.csv", index_col=0, parse_dates=True, float_precision="round_trip")
returns_pct = 100 * returns
print(f"Weekly returns: {len(returns)} weeks, {returns.index[0].date()} to {returns.index[-1].date()}")


# Step 9: Missing Data and Zero Returns (Table B1)
table_b1 = pd.DataFrame({"Missing weeks": missing.sum(), "Missing (%)": 100 * missing.mean()})
table_b1["Zero returns (%)"] = 100 * (returns == 0).mean()
table_b1["Longest zero run (weeks)"] = pd.Series({m: longest_run(returns[m] == 0) for m in MARKETS})
table_b1["Retained"] = table_b1.index.isin(MARKETS)
table_b1 = table_b1.sort_values("Retained", ascending=False, kind="stable")
save(table_b1, "Table_B1_missing_and_zero", digits=1)


# Step 10: Check of the Zero Returns against the Daily Records
rows = []
for m in ["Karsiyang(Matigara)", "Siliguri"]:
    zero_weeks = returns.index[returns[m] == 0]
    daily = raw[m].dropna()
    count = daily.resample("W").count().reindex(zero_weeks, fill_value=0)
    distinct = daily.resample("W").nunique().reindex(zero_weeks, fill_value=0)
    rows.append([m, len(zero_weeks), (count == 0).sum(), (distinct == 1).sum(), count[count > 0].mean()])
save(pd.DataFrame(rows, columns=["Market", "Zero weeks", "No reported price", "Same price on every reported day",
                                 "Reported days per week"]), "Zero_return_check", index=False, digits=1)


# Step 11: Regional Onion Price Volatility Index (ROPVI)
ropvi = returns.std(axis=1, ddof=1).rename("ROPVI")
GROUPS = {"Full": MARKETS, **TIERS}
ropvi_pct = pd.DataFrame({k: returns_pct[v].std(axis=1, ddof=1) for k, v in GROUPS.items()})
ropvi.to_csv(OUT / "ROPVI_index.csv")
ropvi_pct.to_csv(OUT / "ROPVI_tiers_percent.csv")


# Step 12: ROPVI over Time (Figure 2)
fig, ax = plt.subplots(figsize=(12, 6))
ax.plot(ropvi_pct.index, ropvi_pct["Full"], color="black", linewidth=1.5)
ax.set_title("Regional Onion Price Volatility Index (ROPVI) Over Time", fontsize=16, fontweight="bold")
ax.set_xlabel("Year", fontsize=14)
ax.set_ylabel("ROPVI (per cent)", fontsize=14)
ax.tick_params(labelsize=13)
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.set_xlim(pd.Timestamp("2021-01-01"), pd.Timestamp("2026-06-30"))
ax.set_ylim(0, 20)
ax.grid(True, linestyle="--", alpha=0.5)
fig.tight_layout()
fig.savefig(OUT / "Figure2_ROPVI.png", dpi=300)
plt.close(fig)


# Step 13: Correlation between Market Returns and ROPVI (Table 2)
table_2 = returns.corrwith(ropvi).sort_values(ascending=False).to_frame("Correlation")
save(table_2, "Table_2_correlation_with_ROPVI")


# Step 14: Pre-Estimation Diagnostics of ROPVI (Table 3)
y = ropvi_pct["Full"]
jb = stats.jarque_bera(y)
adf = adfuller(y, autolag="AIC")
lb = acorr_ljungbox(y, lags=[10])
lm = het_arch(y - y.mean(), nlags=5)
table_3 = pd.DataFrame([["Mean", y.mean(), np.nan],
                        ["Standard deviation", y.std(), np.nan],
                        ["Skewness", stats.skew(y), np.nan],
                        ["Excess kurtosis", stats.kurtosis(y), np.nan],
                        ["Jarque-Bera", jb.statistic, jb.pvalue],
                        ["ADF", adf[0], adf[1]],
                        ["Ljung-Box Q(10)", lb["lb_stat"].iloc[0], lb["lb_pvalue"].iloc[0]],
                        ["ARCH-LM(5)", lm[0], lm[1]]], columns=["Statistic", "Value", "p-value"])
save(table_3, "Table_3_pre_estimation_diagnostics", index=False)


# Step 15: ARMA Mean Filter
orders = [(p, q) for p in range(4) for q in range(4) if p + q > 0]
arma_aic = pd.DataFrame([[p, q, ARIMA(ropvi, order=(p, 0, q)).fit().aic] for p, q in orders],
                        columns=["p", "q", "AIC"]).sort_values("AIC")
save(arma_aic, "ARMA_order_selection", index=False)
best_p, best_q = arma_aic.iloc[0][["p", "q"]].astype(int)
arma_resid = ARIMA(ropvi, order=(best_p, 0, best_q)).fit().resid.rename("Residuals_eps_t")
arma_resid.to_csv(OUT / "ROPVI_filtered_residuals.csv")


# Step 16: ARCH-LM Test on the Filtered Residuals
arch_lm = het_arch(arma_resid, nlags=4)
save(pd.DataFrame([["LM", arch_lm[0], arch_lm[1]], ["F", arch_lm[2], arch_lm[3]]],
                  columns=["Statistic", "Value", "p-value"]), "ARCH_LM_test", index=False)


# Step 17: Engle-Ng Sign Bias Test on ROPVI
baseline = arch_model(100 * arma_resid, vol="GARCH", p=1, q=1, rescale=False).fit(disp="off")
en = engle_ng(baseline.resid, baseline.conditional_volatility)
save(pd.DataFrame([[en.fvalue, en.f_pvalue]], columns=["F", "Joint p-value"]), "Engle_Ng_ROPVI", index=False)


# Step 18: AR(1)-GARCH(1,1) Models of the Four ROPVI Series (Table A1 and Equation 10)
fits, rows = {}, []
for k in ropvi_pct:
    for dist in ["normal", "t"]:
        r = fits[k, dist] = fit_garch(ropvi_pct[k], dist)
        P, S = r.params, r.std_err
        ab = P["alpha[1]"] + P["beta[1]"]
        V = r.param_cov.loc[["alpha[1]", "beta[1]"], ["alpha[1]", "beta[1]"]].values
        row = {"Series": k, "Dist": dist}
        for label, key in zip(["c", "phi", "omega", "alpha", "beta", "nu"],
                              ["Const", P.index[1], "omega", "alpha[1]", "beta[1]", "nu"]):
            row[label], row[label + " SE"] = P.get(key, np.nan), S.get(key, np.nan)
            row[label + " p"] = r.pvalues.get(key, np.nan)
        interior = ab < IGARCH_LIMIT
        wald = (ab - 1) / np.sqrt(V.sum()) if interior else np.nan
        row.update({"alpha+beta": ab, "Half-life": np.log(0.5) / np.log(ab) if interior else np.nan,
                    "Wald z": wald, "Wald p": stats.norm.cdf(wald), "AIC": r.aic})
        rows.append(row)
save(pd.DataFrame(rows), "Table_A1_ROPVI_GARCH", index=False, digits=3)


# Step 19: Error Distribution and Residual Checks
normal, student = fits["Full", "normal"], fits["Full", "t"]
lr = 2 * (student.loglikelihood - normal.loglikelihood)
z_n, z_t = normal.std_resid.dropna(), student.std_resid.dropna()
jb = stats.jarque_bera(z_n)
checks = [["AIC, Normal", normal.aic, np.nan],
          ["AIC, Student-t", student.aic, np.nan],
          ["Likelihood ratio", lr, stats.chi2.sf(lr, 1)],
          ["Excess kurtosis, Normal residuals", stats.kurtosis(z_n), np.nan],
          ["Skewness, Normal residuals", stats.skew(z_n), np.nan],
          ["Jarque-Bera, Normal residuals", jb.statistic, jb.pvalue]]
for label, series in [["Ljung-Box(10), Student-t residuals", z_t],
                      ["Ljung-Box(10), squared Student-t residuals", z_t ** 2]]:
    lb = acorr_ljungbox(series, lags=[10])
    checks.append([label, lb["lb_stat"].iloc[0], lb["lb_pvalue"].iloc[0]])
lm = het_arch(z_t, nlags=5)
checks.append(["ARCH-LM(5), Student-t residuals", lm[0], lm[1]])
save(pd.DataFrame(checks, columns=["Statistic", "Value", "p-value"]), "ROPVI_model_checks", index=False)


# Step 20: Seasonality
all_series = {"Mean return": returns_pct.mean(axis=1), **{k: ropvi_pct[k] for k in ropvi_pct}}
months = pd.get_dummies(returns.index.month, drop_first=True).astype(float).values


def month_test(target, X):
    fit = sm.OLS(target, X).fit(cov_type="HAC", cov_kwds={"maxlags": 4}, use_t=True)
    R = np.zeros((11, X.shape[1]))
    R[:, -11:] = np.eye(11)
    test = fit.f_test(R)
    return float(np.squeeze(test.fvalue)), float(test.pvalue)


def ar1_parts(v):
    X = np.column_stack([np.ones(len(v) - 1), v[:-1]])
    b = np.linalg.lstsq(X, v[1:], rcond=None)[0]
    return X, v[1:], v[1:] - X @ b


rows = []
for name, s in all_series.items():
    v = s.values
    X, target, e = ar1_parts(v)
    f_mean, p_mean = month_test(target, np.column_stack([X, months[1:]]))
    f_var, p_var = month_test(e ** 2, np.column_stack([np.ones(len(e)), months[1:]]))
    adjusted = s - s.groupby(s.index.month).transform("mean") + s.mean()
    r2 = 100 * (1 - ((adjusted - adjusted.mean()) ** 2).sum() / ((s - s.mean()) ** 2).sum())
    before, after = het_arch(e, nlags=5), het_arch(ar1_parts(adjusted.values)[2], nlags=5)
    persistence = [fit_garch(q, "t").params[["alpha[1]", "beta[1]"]].sum() for q in (s, adjusted)]
    rows.append([name, f_mean, p_mean, f_var, p_var, r2, before[1], after[1], *persistence])
save(pd.DataFrame(rows, columns=["Series", "F mean", "p mean", "F variance", "p variance", "Month R2 (%)",
                                 "ARCH-LM p", "ARCH-LM p adjusted", "alpha+beta", "alpha+beta adjusted"]),
     "Seasonality_tests", index=False)
save(pd.DataFrame({k: s.groupby(s.index.month).mean() for k, s in all_series.items()}).rename_axis("Month"),
     "Monthly_means", digits=2)


# Step 21: AR(1)-GARCH(1,1) Models of the Eleven Markets (Table A3)
rows, market_fits = [], {}
for m in MARKETS:
    r = market_fits[m] = fit_garch(returns_pct[m], "t")
    row = {"Market": m}
    for label, key in zip(["omega", "alpha", "beta", "nu"], ["omega", "alpha[1]", "beta[1]", "nu"]):
        row[label], row[label + " SE"] = r.params[key], r.std_err[key]
    row["alpha+beta"] = r.params["alpha[1]"] + r.params["beta[1]"]
    rows.append(row)
save(pd.DataFrame(rows), "Table_A3_market_GARCH", index=False, digits=3)
std_resid = pd.DataFrame({m: r.std_resid for m, r in market_fits.items()}).dropna()
std_resid.to_csv(OUT / "Market_standardised_residuals.csv")


# Step 22: Engle-Ng Sign Bias Test for Each Market (Table C1)
rows = []
for m, r in market_fits.items():
    en = engle_ng(r.resid.dropna(), r.conditional_volatility.dropna())
    rows.append([m, *en.pvalues.iloc[1:], en.fvalue, en.f_pvalue])
save(pd.DataFrame(rows, columns=["Market", "Sign bias p", "Negative size p", "Positive size p", "F", "Joint p"]),
     "Table_C1_Engle_Ng_markets", index=False, digits=3)


# Step 23: Volatility Co-Movement Network (Table 4)
G_comove, centrality = comovement_network(std_resid)
edges = pd.DataFrame([[a, b, d["weight"]] for a, b, d in G_comove.edges(data=True)],
                     columns=["Market 1", "Market 2", "Correlation"]).sort_values("Correlation", ascending=False)
save(edges, "Table_4_network_edges", index=False)
print(f"Edges: {len(edges)}, mean weight: {edges['Correlation'].mean():.3f}")


# Step 24: Eigenvector Centrality (Table 5)
save(centrality.sort_values(ascending=False).to_frame("Centrality").rename_axis("Market"),
     "Table_5_eigenvector_centrality")


# Step 25: Eigenvector Centrality without a GARCH Model
ar1_resid = pd.DataFrame({m: ar1_parts(returns_pct[m].values)[2] for m in MARKETS})
save(comovement_network(ar1_resid)[1].sort_values(ascending=False).to_frame("Centrality").rename_axis("Market"),
     "Centrality_without_GARCH")


# Step 26: Granger Causality Network (Table 6)
granger = granger_network(returns_pct)
granger.to_csv(OUT / "Granger_110_tests.csv", index=False)
degree_table = degrees(granger, MARKETS).sort_values(["Out", "In"], ascending=[False, True])
save(degree_table.rename_axis("Market"), "Table_6_Granger_degrees")
print(f"Significant links: {granger['Significant'].sum()} of {len(granger)} "
      f"(unadjusted p < 0.05: {(granger['p'] < 0.05).sum()})")


# Step 27: Granger Causality Network Plot (Figure 3)
G = nx.DiGraph()
G.add_nodes_from(MARKETS)
G.add_edges_from(granger.loc[granger["Significant"], ["Source", "Target"]].values)
palette = {"Exporters": "#d73027", "Intermediate": "#fee090", "Takers": "#4575b4"}
fig = plt.figure(figsize=(12, 10))
pos = nx.spring_layout(G, k=1.5, seed=42)
nx.draw_networkx_nodes(G, pos, node_color=[palette[TIER_OF[n]] for n in G], edgecolors="black",
                       node_size=2500, alpha=0.9)
nx.draw_networkx_edges(G, pos, edge_color="gray", arrows=True, arrowsize=20, node_size=2500,
                       alpha=0.6, connectionstyle="arc3,rad=0.1")
nx.draw_networkx_labels(G, pos, font_size=9, font_weight="bold")
plt.legend(handles=[mpatches.Patch(color=palette["Exporters"], label="Primary Exporters"),
                    mpatches.Patch(color=palette["Intermediate"], label="Intermediate Hubs"),
                    mpatches.Patch(color=palette["Takers"], label="Price-Takers (Sinks)")],
           loc="upper right", fontsize=12)
plt.title("Directional Volatility Spillover Network (Granger Causality)", fontsize=16, fontweight="bold")
plt.axis("off")
plt.tight_layout()
fig.savefig(OUT / "Figure3_Granger_network.png", dpi=300)
plt.close(fig)


# Step 28: Three-Tier Market Typology (Table 7)
table_7 = degrees(granger, MARKETS)
table_7.insert(0, "Centrality", centrality)
table_7.insert(0, "Tier", pd.Series(TIER_OF))
save(table_7.sort_values(["Tier", "Centrality"], ascending=[True, False]).rename_axis("Market"),
     "Table_7_market_tiers")


# Step 29: Number of Tiers (Silhouette Width)
X = table_7[["Centrality", "Net"]].astype(float)
X = (X - X.mean()) / X.std(ddof=0)
tree = linkage(X.values, "ward")
rows = []
for n in (2, 3, 4):
    label = fcluster(tree, n, "maxclust")
    members = " | ".join(", ".join(X.index[label == i]) for i in np.unique(label))
    rows.append([n, silhouette_score(X.values, label), members])
save(pd.DataFrame(rows, columns=["Tiers", "Silhouette", "Members"]), "Number_of_tiers", index=False, digits=3)


# Step 30: Networks without Imputed Values
span = returns.index.union(returns.index - pd.Timedelta(weeks=1))
imputed_price = missing[MARKETS].reindex(span, fill_value=True)
imputed_return = (imputed_price | imputed_price.shift(1, fill_value=True)).loc[returns.index]
clean_weeks = returns.index[~imputed_return.any(axis=1)]
centrality_clean = comovement_network(std_resid.loc[std_resid.index.intersection(clean_weeks)])[1]


def granger_clean(source, target):
    valid = ~(imputed_return[source] | imputed_return[target])
    D = pd.DataFrame({"y": returns_pct[target]})
    keep = valid.copy()
    for lag in range(1, GRANGER_LAG + 1):
        D[f"y{lag}"] = returns_pct[target].shift(lag)
        D[f"x{lag}"] = returns_pct[source].shift(lag)
        keep &= valid.shift(lag, fill_value=False)
    D = D[keep].dropna()
    own = [f"y{lag}" for lag in range(1, GRANGER_LAG + 1)]
    other = [f"x{lag}" for lag in range(1, GRANGER_LAG + 1)]
    restricted = sm.OLS(D["y"], sm.add_constant(D[own])).fit()
    return sm.OLS(D["y"], sm.add_constant(D[own + other])).fit().compare_f_test(restricted)[1]


tests_clean = adjust([[s, t, granger_clean(s, t)] for s in MARKETS for t in MARKETS if s != t])
table_clean = degrees(tests_clean, MARKETS)
table_clean.insert(0, "Centrality", centrality_clean)
table_clean.insert(0, "Tier", pd.Series(TIER_OF))
save(table_clean.sort_values(["Tier", "Centrality"], ascending=[True, False]).rename_axis("Market"),
     "Networks_without_imputed_values", digits=3)
print(f"Weeks without imputation: {len(clean_weeks)}, significant links: {tests_clean['Significant'].sum()}")


# Step 31: Networks by Sample Period and after Seasonal Adjustment
samples = {"Weeks 1-216": returns_pct.iloc[:N_TRAIN],
           "Monthly means removed": returns_pct - returns_pct.groupby(returns.index.month).transform("mean"),
           "Before 23 April 2023": returns_pct[returns.index < BREAK_DATE],
           "From 23 April 2023": returns_pct[returns.index >= BREAK_DATE]}
tables = {}
for name, x in samples.items():
    tables[name], links = network_table(x)
    print(f"\n{name}: {len(x)} weeks, {links} significant links")
save(pd.concat(tables, names=["Sample", "Market"]), "Networks_by_sample", digits=3)


# Step 32: Out-of-Sample Forecasts and Benchmarks (Table 8)
rows, forecasts = [], {}
for k in ropvi_pct:
    y = ropvi_pct[k]
    actual = y.iloc[N_TRAIN:].values
    forecasts[k] = {"Normal GARCH": fixed_forecast(y, "normal")[0],
                    "Student-t GARCH": fixed_forecast(y, "t")[0],
                    "Historical mean": y.expanding().mean().shift(1).iloc[N_TRAIN:].values,
                    "Random walk": y.shift(1).iloc[N_TRAIN:].values}
    errors = {name: actual - f for name, f in forecasts[k].items()}
    for name, e in errors.items():
        dm_hm = dm_hln(e, errors["Historical mean"]) if name != "Historical mean" else (np.nan, np.nan)
        dm_nt = dm_hln(e, errors["Student-t GARCH"]) if name == "Normal GARCH" else (np.nan, np.nan)
        rows.append([k, name, rmse(e), np.mean(np.abs(e)), rmse(e) / actual.mean(),
                     rmse(e) / actual.std(ddof=1), *dm_hm, *dm_nt])
save(pd.DataFrame(rows, columns=["Series", "Forecast", "RMSE", "MAE", "RMSE/mean", "RMSE/SD", "DM vs HM",
                                 "p vs HM", "DM N vs t", "p N vs t"]), "Table_8_forecasts", index=False, digits=3)


# Step 33: Persistence in the Estimation Weeks
rows = [[k, dist, fit_garch(ropvi_pct[k], dist, last_obs=N_TRAIN).params[["alpha[1]", "beta[1]"]].sum()]
        for k in ropvi_pct for dist in ["normal", "t"]]
save(pd.DataFrame(rows, columns=["Series", "Dist", "alpha+beta"]), "Persistence_weeks_1_216", index=False)


# Step 34: Conditional Mean Forecast Check
rows = []
for k in ropvi_pct:
    actual = ropvi_pct[k].iloc[N_TRAIN:].values
    e_hm = actual - forecasts[k]["Historical mean"]
    for dist in ["normal", "t"]:
        e = actual - fixed_forecast(ropvi_pct[k], dist)[1]
        rows.append([k, dist, rmse(e), rmse(e_hm), *dm_hln(e, e_hm)])
save(pd.DataFrame(rows, columns=["Series", "Dist", "RMSE", "RMSE HM", "DM vs HM", "p"]),
     "Conditional_mean_forecasts", index=False, digits=3)


# Step 35: Forecast Plot by Tier (Figure 4)
titles = {"Full": "ROPVI-Full (All Markets)", "Exporters": "ROPVI-Exporters (Primary Hubs)",
          "Intermediate": "ROPVI-Intermediate (Transit Hubs)", "Takers": "ROPVI-Takers (Peripheral Sinks)"}
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
for ax, k in zip(axes.flat, titles):
    actual = ropvi_pct[k].iloc[N_TRAIN:]
    ax.plot(actual.index, actual, color="black", linewidth=1.4, alpha=0.75, label="Realised ROPVI")
    ax.plot(actual.index, forecasts[k]["Normal GARCH"], color="#1f77b4", linestyle="--", linewidth=2.2,
            label="Normal forecast")
    ax.plot(actual.index, forecasts[k]["Student-t GARCH"], color="#d62728", linestyle=":", linewidth=2.6,
            label="Student-t forecast")
    ax.set_title(titles[k], fontsize=16, fontweight="bold")
    ax.set_ylabel("ROPVI (per cent)", fontsize=15)
    ax.set_ylim(bottom=0)
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.tick_params(labelsize=14)
    ax.grid(True, linestyle="--", alpha=0.5)
handles, labels = axes[0, 0].get_legend_handles_labels()
fig.legend(handles, labels, loc="upper center", ncol=3, fontsize=16, frameon=False)
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(OUT / "Figure4_forecasts.png", dpi=300)
plt.close(fig)


# Step 36: Parameter Stability in Rolling Windows (Table A2)
rows = []
for k in ropvi_pct:
    for dist in ["normal", "t"]:
        for w in range(len(ropvi_pct) - N_TRAIN):
            P = fit_garch(ropvi_pct[k].iloc[w:w + N_TRAIN], dist).params
            rows.append([k, dist, w + 1, P["alpha[1]"], P["beta[1]"], P["alpha[1]"] + P["beta[1]"],
                         P.get("nu", np.nan)])
rolling = pd.DataFrame(rows, columns=["Series", "Dist", "Window", "alpha", "beta", "alpha+beta", "nu"])
rolling.to_csv(OUT / "Rolling_window_parameters.csv", index=False)
table_a2 = rolling.groupby(["Series", "Dist"], sort=False)[["alpha", "beta", "alpha+beta", "nu"]].agg(["mean", "std"])
table_a2.columns = [f"{a} {b}" for a, b in table_a2.columns]
save(table_a2.reset_index(), "Table_A2_rolling_windows", index=False, digits=3)


# Step 37: Forecasts with and without Tiers
rows = []
for dist in ["normal", "t"]:
    full = fixed_forecast(ropvi_pct["Full"], dist)[0]
    for k in TIERS:
        train_mean = ropvi_pct.iloc[:N_TRAIN].mean()
        actual = ropvi_pct[k].iloc[N_TRAIN:].values
        e_tier = actual - fixed_forecast(ropvi_pct[k], dist)[0]
        e_full = actual - full * train_mean[k] / train_mean["Full"]
        rows.append([k, dist, rmse(e_tier), rmse(e_full), *dm_hln(e_tier, e_full)])
save(pd.DataFrame(rows, columns=["Tier", "Dist", "RMSE tier model", "RMSE rescaled Full model", "DM", "p"]),
     "Forecasts_with_and_without_tiers", index=False, digits=3)


# Step 38: Sampling Error of the ROPVI Indices
rows = []
for k, members in GROUPS.items():
    n = len(members)
    c4 = np.sqrt(2 / (n - 1)) * np.exp(gammaln(n / 2) - gammaln((n - 1) / 2))
    y = ropvi_pct[k].values
    hac = sm.OLS(y, np.ones(len(y))).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
    rows.append([k, n, n - 1, 100 * np.sqrt(1 - c4 ** 2) / c4, y.mean(), hac.bse[0]])
save(pd.DataFrame(rows, columns=["Series", "Markets", "df", "Weekly relative SE (%)", "Mean", "SE of mean"]),
     "Sampling_error", index=False, digits=2)


# Step 39: Structural Breaks
rng = np.random.default_rng(SEED)


def projections(X):
    n = len(X)
    basis = lambda M: np.linalg.qr(M)[0]
    points = range(int(np.ceil(TRIM * n)), int(np.floor((1 - TRIM) * n)) + 1)
    return list(points), basis(X), [(basis(X[:k]), basis(X[k:])) for k in points]


def sup_f(Y, X, P):
    points, Q, splits = P
    n, p = X.shape
    total = (Y ** 2).sum(0)
    rss0 = total - ((Q.T @ Y) ** 2).sum(0)
    F = []
    for k, (Q1, Q2) in zip(points, splits):
        rss1 = total - ((Q1.T @ Y[:k]) ** 2).sum(0) - ((Q2.T @ Y[k:]) ** 2).sum(0)
        F.append(((rss0 - rss1) / p) / (rss1 / (n - 2 * p)))
    F = np.array(F)
    return F.max(0), F.argmax(0)


def break_test(target, X):
    P = projections(X)
    e = target - X @ np.linalg.lstsq(X, target, rcond=None)[0]
    f, i = sup_f(target[:, None], X, P)
    boot = sup_f(e[:, None] * rng.standard_normal((len(target), BOOTSTRAP)), X, P)[0]
    return f[0], (1 + (boot >= f[0]).sum()) / (BOOTSTRAP + 1), P[0][i[0]]


rows = []
for name, s in all_series.items():
    v, dates = s.values, s.index[1:]
    X, target, e = ar1_parts(v)
    f, p, k = break_test(target, X)
    f_var, p_var, k_var = break_test(e ** 2, np.ones((len(e), 1)))
    rows.append([name, f, p, dates[k].date(), v[:k + 1].mean(), v[k + 1:].mean(), f_var, p_var, dates[k_var].date()])
save(pd.DataFrame(rows, columns=["Series", "sup-F", "p", "Break date", "Mean before", "Mean after",
                                 "sup-F variance", "p variance", "Variance break date"]),
     "Structural_breaks", index=False, digits=3)
