# North-Bengal-Onion-Volatility

Data and Python code for the paper **"Volatility Co-movement Network and Tiered Volatility Forecasting for Onion Markets in North Bengal, India"** by Nir Kamal Dahal, Manzoor A. Khanday and Bishal Gurung.

The study builds the Regional Onion Price Volatility Index (ROPVI) for eleven APMC markets, tests and models its volatility, constructs a co-movement network and a Granger causality network, groups the markets into three tiers, and evaluates one-week-ahead forecasts.

## Files

| File | Content |
|---|---|
| `complete_analysis.py` | The complete analysis in one file, from the raw daily prices to the final results, in 39 steps |
| `data/Clean_Data_without_removing_market.xlsx` | Raw data: daily modal prices of all sixteen markets, with the missing prices left blank (1 January 2021 to 19 March 2026) |
| `results/` | Tables and figures written by the code |
| `requirements.txt` | Package versions used to produce `results/` |

Source of the prices: Agmarknet, https://www.agmarknet.gov.in

## Data preparation and imputation

The raw file is the only input. The code prepares the data as follows:

1. **Weekly prices (Step 4).** Weekly prices are the means of the daily modal prices in each week (weeks end on Sunday). This gives 273 weeks.
2. **Removal of markets (Step 5).** Markets with more than 35% of their weekly prices missing are removed: Baxirhat, Cooch Behar, Darjeeling, Islampur and Raiganj. Eleven markets remain, with 229 missing weekly prices.
3. **Linear interpolation (Step 6).** Up to two consecutive missing weeks in each gap are filled by linear interpolation (59 prices).
4. **MICE (Step 7).** The remaining 170 prices are filled by chained equations, using the prices of the other markets. The code uses `IterativeImputer` from scikit-learn with Bayesian ridge regression, 10 cycles and a fixed random seed (42). It gives one completed data set. Prices are rounded to two decimals. The imputation stops after 10 cycles, before full convergence (108 cycles). When it is run to convergence, some values change slightly (for example, 68 significant Granger links instead of 70), but the three tiers and the main conclusions stay the same.
5. **Log returns (Step 8).** Weekly log returns are computed from the completed prices. The first return (week ending 10 January 2021) is excluded, because the first weekly price covers only three days. This leaves 271 weekly returns, from 17 January 2021 to 22 March 2026.

The completed prices and the returns are saved in `results/`. Both networks are also re-estimated without any imputed value in Step 30.

## How to run

Python 3.13 was used.

```
pip install -r requirements.txt
python complete_analysis.py
```

The run takes about one minute or less on a normal computer. All output is written to `results/`.

## Steps and outputs

| Step | Analysis | In the paper | Output in `results/` |
|---|---|---|---|
| 1-3 | Settings, functions and raw data | | |
| 4-5 | Weekly prices and removal of markets | Section 2.1 | |
| 6-7 | Linear interpolation and MICE | Sections 2.1 and 3.1 | `Imputation_summary.csv`, `Weekly_prices_after_imputation.csv` |
| 8 | Weekly log returns | Equation 1 | `Weekly_log_returns.csv` |
| 9 | Missing data and zero returns | Table B1 | `Table_B1_missing_and_zero.csv` |
| 10 | Zero returns against the daily records | Section 3.1 | `Zero_return_check.csv` |
| 11 | ROPVI, all markets and tiers | Equation 2 | `ROPVI_index.csv`, `ROPVI_tiers_percent.csv` |
| 12 | ROPVI over time | Figure 2 | `Figure2_ROPVI.png` |
| 13 | Correlation of market returns with ROPVI | Table 2 | `Table_2_correlation_with_ROPVI.csv` |
| 14 | Pre-estimation diagnostics, ADF test | Table 3, Section 3.2 | `Table_3_pre_estimation_diagnostics.csv` |
| 15 | ARMA mean filter | Section 3.2 | `ARMA_order_selection.csv`, `ROPVI_filtered_residuals.csv` |
| 16 | ARCH-LM test | Section 3.3 | `ARCH_LM_test.csv` |
| 17 | Engle-Ng test on ROPVI | Section 3.3 | `Engle_Ng_ROPVI.csv` |
| 18 | AR(1)-GARCH(1,1) models of ROPVI | Table A1, Equation 10 | `Table_A1_ROPVI_GARCH.csv` |
| 19 | Error distribution and residual checks | Section 3.4 | `ROPVI_model_checks.csv` |
| 20 | Seasonality | Section 3.4 | `Seasonality_tests.csv`, `Monthly_means.csv` |
| 21 | AR(1)-GARCH(1,1) models of the markets | Table A3 | `Table_A3_market_GARCH.csv`, `Market_standardised_residuals.csv` |
| 22 | Engle-Ng test for each market | Table C1 | `Table_C1_Engle_Ng_markets.csv` |
| 23 | Co-movement network | Table 4 | `Table_4_network_edges.csv` |
| 24 | Eigenvector centrality | Table 5 | `Table_5_eigenvector_centrality.csv` |
| 25 | Centrality without a GARCH model | Section 3.6 | `Centrality_without_GARCH.csv` |
| 26 | Granger causality, lag 2, Benjamini-Hochberg adjustment | Table 6 | `Table_6_Granger_degrees.csv`, `Granger_110_tests.csv` |
| 27 | Granger network plot | Figure 3 | `Figure3_Granger_network.png` |
| 28 | Three market tiers | Table 7 | `Table_7_market_tiers.csv` |
| 29 | Number of tiers | Section 3.8 | `Number_of_tiers.csv` |
| 30 | Networks without imputed values | Section 3.1, Appendix B | `Networks_without_imputed_values.csv` |
| 31 | Networks for weeks 1-216, after seasonal adjustment, and before and after April 2023 | Section 3.9 | `Networks_by_sample.csv` |
| 32 | Forecasts and benchmarks | Table 8 | `Table_8_forecasts.csv` |
| 33 | Persistence in the estimation weeks | Section 3.9 | `Persistence_weeks_1_216.csv` |
| 34 | Conditional mean forecasts | Section 2.5 | `Conditional_mean_forecasts.csv` |
| 35 | Forecast plot | Figure 4 | `Figure4_forecasts.png` |
| 36 | Rolling windows | Table A2 | `Table_A2_rolling_windows.csv`, `Rolling_window_parameters.csv` |
| 37 | Forecasts with and without tiers | Section 3.9 | `Forecasts_with_and_without_tiers.csv` |
| 38 | Sampling error of the indices | Section 3.9 | `Sampling_error.csv` |
| 39 | Structural breaks | Section 3.9 | `Structural_breaks.csv` |

Table 1 (list of markets) and Figure 1 (location map) are not produced by the code.

## Notes

- Returns and ROPVI are multiplied by 100 (per cent) before the GARCH models are fitted. Automatic rescaling is switched off.
- The three tiers are entered in Step 1, because the ROPVI of each tier is needed early in the code. The evidence for them is produced in Steps 23-29.
- Returns are stored with 16 significant digits, so that the GARCH results are the same in every run on the same computer and package versions.
- GARCH parameters are estimated by numerical optimisation, so the last digits can differ slightly between computers. This is visible mainly for Mekhliganj, where one shock is almost exactly zero (omega 83.852 or 83.941 in Table A3; joint p-value 0.926 or 0.931 in Table C1).
- The bootstrap in Step 39 uses a fixed random seed.
