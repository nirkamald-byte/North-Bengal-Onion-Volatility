Python 3.13.5 (tags/v3.13.5:6cb20a2, Jun 11 2025, 16:15:46) [MSC v.1943 64 bit (AMD64)] on win32
Enter "help" below or click "Help" above for more information.

= RESTART: C:\Users\nirka\OneDrive\Desktop\Final Code Jan first\complete_analysis.py
Daily prices: 1904 days, 16 markets
Weekly prices: 273 weeks, 2021-01-03 to 2026-03-22
Removed: Baxirhat, Coochbehar, Darjeeling, Islampur, Raiganj
Retained: Alipurduar, Falakata, Dinhata, Mekhliganj, Pundibari, Karsiyang(Matigara), Siliguri, Belacoba, Dhupguri, Jalpaiguri Sadar, Moynaguri

Imputation_summary
                     Missing weeks  Filled by interpolation  Filled by MICE  Still missing
Market                                                                                    
Alipurduar                       0                        0               0              0
Falakata                        25                        3              22              0
Dinhata                         48                        6              42              0
Mekhliganj                      49                       10              39              0
Pundibari                       48                       14              34              0
Karsiyang(Matigara)             11                        2               9              0
Siliguri                        19                        6              13              0
Belacoba                         8                        6               2              0
Dhupguri                         9                        4               5              0
Jalpaiguri Sadar                 6                        4               2              0
Moynaguri                        6                        4               2              0
Total                          229                       59             170              0
Weekly returns: 271 weeks, 2021-01-17 to 2026-03-22

Table_B1_missing_and_zero
                     Missing weeks  Missing (%)  Zero returns (%)  Longest zero run (weeks)  Retained
Alipurduar                       0          0.0               3.7                       1.0      True
Falakata                        25          9.2               3.3                       2.0      True
Dinhata                         48         17.6               3.0                       2.0      True
Mekhliganj                      49         17.9               3.7                       2.0      True
Pundibari                       48         17.6               6.6                       5.0      True
Karsiyang(Matigara)             11          4.0              43.2                      18.0      True
Siliguri                        19          7.0              39.1                      19.0      True
Belacoba                         8          2.9               6.6                       4.0      True
Dhupguri                         9          3.3               9.2                       4.0      True
Jalpaiguri Sadar                 6          2.2               8.1                       3.0      True
Moynaguri                        6          2.2               7.0                       3.0      True
Baxirhat                       162         59.3               NaN                       NaN     False
Coochbehar                     197         72.2               NaN                       NaN     False
Darjeeling                     168         61.5               NaN                       NaN     False
Islampur                       254         93.0               NaN                       NaN     False
Raiganj                        239         87.5               NaN                       NaN     False

Zero_return_check
             Market  Zero weeks  No reported price  Same price on every reported day  Reported days per week
Karsiyang(Matigara)         117                  0                               117                     6.0
           Siliguri         106                  4                               100                     5.9

Table_2_correlation_with_ROPVI
                     Correlation
Alipurduar                0.0132
Moynaguri                -0.0178
Dhupguri                 -0.0343
Belacoba                 -0.0372
Jalpaiguri Sadar         -0.0408
Karsiyang(Matigara)      -0.0411
Siliguri                 -0.0431
Falakata                 -0.0717
Dinhata                  -0.0821
Pundibari                -0.1329
Mekhliganj               -0.1542

Table_3_pre_estimation_diagnostics
         Statistic   Value  p-value
              Mean  5.8862      NaN
Standard deviation  3.6309      NaN
          Skewness  1.2355      NaN
   Excess kurtosis  1.3483      NaN
       Jarque-Bera 89.4665      0.0
               ADF -7.9351      0.0
   Ljung-Box Q(10) 84.2043      0.0
        ARCH-LM(5) 32.0532      0.0

ARMA_order_selection
 p  q        AIC
 1  1 -1075.0420
 2  0 -1074.7330
 1  0 -1073.4979
 1  2 -1073.1878
 2  1 -1072.8613
 3  0 -1072.7910
 1  3 -1071.8497
 0  2 -1071.4891
 2  2 -1071.0509
 3  1 -1070.7524
 0  3 -1070.6121
 3  3 -1069.8535
 3  2 -1069.2978
 2  3 -1069.2011
 0  1 -1060.6015

ARCH_LM_test
Statistic   Value  p-value
       LM 17.3881   0.0016
        F  4.5628   0.0014

Engle_Ng_ROPVI
     F  Joint p-value
0.7603         0.5172

Table_A1_ROPVI_GARCH
      Series   Dist     c  c SE  c p   phi  phi SE  phi p  omega  omega SE  omega p  alpha  alpha SE  alpha p  beta  beta SE  beta p    nu  nu SE  nu p  alpha+beta  Half-life  Wald z  Wald p      AIC
        Full normal 3.313 0.407  0.0 0.418   0.066  0.000  4.814     1.911    0.012  0.186     0.084    0.026 0.375    0.167   0.025   NaN    NaN   NaN       0.560      1.197  -2.636   0.004 1408.745
        Full      t 3.081 0.410  0.0 0.391   0.071  0.000  4.008     1.473    0.007  0.224     0.098    0.022 0.434    0.130   0.001 6.270  3.028 0.038       0.657      1.652  -2.447   0.007 1400.929
   Exporters normal 0.608 0.107  0.0 0.555   0.067  0.000  0.695     0.338    0.040  0.043     0.035    0.213 0.520    0.129   0.000   NaN    NaN   NaN       0.563      1.205  -3.139   0.001  896.660
   Exporters      t 0.302 0.055  0.0 0.548   0.074  0.000  0.497     0.280    0.076  0.537     0.225    0.017 0.463    0.158   0.003 2.436  0.202 0.000       1.000        NaN     NaN     NaN  729.450
Intermediate normal 3.355 0.921  0.0 0.348   0.171  0.042  4.654     2.083    0.025  0.339     0.318    0.287 0.468    0.164   0.004   NaN    NaN   NaN       0.807      3.227  -0.932   0.176 1537.804
Intermediate      t 3.198 0.379  0.0 0.210   0.071  0.003  2.679     1.855    0.149  0.219     0.179    0.222 0.708    0.175   0.000 3.093  0.664 0.000       0.927      9.193  -0.819   0.206 1486.269
      Takers normal 2.268 0.456  0.0 0.503   0.082  0.000  3.018     1.352    0.026  0.378     0.168    0.024 0.522    0.062   0.000   NaN    NaN   NaN       0.900      6.587  -0.625   0.266 1516.498
      Takers      t 2.105 0.355  0.0 0.400   0.070  0.000  3.680     1.493    0.014  0.407     0.156    0.009 0.506    0.082   0.000 3.492  0.808 0.000       0.913      7.601  -0.561   0.287 1476.336

ROPVI_model_checks
                                 Statistic     Value  p-value
                               AIC, Normal 1408.7452      NaN
                            AIC, Student-t 1400.9292      NaN
                          Likelihood ratio    9.8161   0.0017
         Excess kurtosis, Normal residuals    1.1741      NaN
                Skewness, Normal residuals    1.0411      NaN
             Jarque-Bera, Normal residuals   64.2816   0.0000
        Ljung-Box(10), Student-t residuals   10.6394   0.3863
Ljung-Box(10), squared Student-t residuals    3.5794   0.9643
           ARCH-LM(5), Student-t residuals    1.6171   0.8992

Seasonality_tests
      Series  F mean  p mean  F variance  p variance  Month R2 (%)  ARCH-LM p  ARCH-LM p adjusted  alpha+beta  alpha+beta adjusted
 Mean return  3.6470  0.0001      4.8076      0.0000       19.7878     0.0305              0.0062      0.7138               0.6621
        Full  2.7494  0.0022      2.1336      0.0186       10.8074     0.0103              0.0021      0.6573               0.5865
   Exporters  1.6207  0.0930      1.8436      0.0473        9.3085     0.2366              0.4009      1.0000               1.0000
Intermediate  2.1331  0.0186      2.1083      0.0202        7.7552     0.1526              0.2807      0.9274               0.8656
      Takers  1.6819  0.0776      2.1955      0.0151        9.7504     0.0001              0.0001      0.9128               0.9013

Monthly_means
       Mean return  Full  Exporters  Intermediate  Takers
Month                                                    
1            -0.80  5.15       1.16          4.72    4.15
2            -0.15  3.97       0.78          3.81    3.41
3            -6.07  7.22       2.17          7.14    4.85
4            -4.56  7.34       2.15          6.23    6.85
5             1.64  7.21       1.55          5.40    7.68
6             4.10  6.28       1.57          5.14    6.63
7             1.62  6.57       0.94          4.54    7.41
8             2.45  3.84       1.01          3.30    3.19
9             0.02  4.69       1.60          6.14    3.62
10            4.28  6.64       0.86          7.37    5.20
11           -0.72  5.54       0.96          6.21    5.58
12           -3.77  6.17       1.65          5.48    4.61

Table_A3_market_GARCH
             Market  omega  omega SE  alpha  alpha SE  beta  beta SE    nu  nu SE  alpha+beta
         Alipurduar 58.044    18.521  0.376     0.198 0.194    0.086 3.048  0.647       0.570
           Falakata 24.296    37.433  0.201     0.240 0.626    0.488 3.564  0.818       0.827
            Dinhata 29.496   179.923  0.488     0.428 0.512    1.801 2.447  0.300       1.000
         Mekhliganj 83.941    46.420  0.419     0.427 0.175    0.123 2.547  0.478       0.594
          Pundibari 80.390    55.993  0.920     0.341 0.080    0.223 2.273  0.110       1.000
Karsiyang(Matigara) 54.197    24.466  1.000     0.248 0.000    0.054 2.200  0.049       1.000
           Siliguri 41.399    22.231  1.000     0.254 0.000    0.071 2.246  0.066       1.000
           Belacoba 25.600    57.849  0.389     0.173 0.611    0.404 2.389  0.157       1.000
           Dhupguri 21.419    32.109  0.383     0.161 0.617    0.317 2.405  0.155       1.000
   Jalpaiguri Sadar 25.230    54.654  0.376     0.190 0.624    0.478 2.387  0.204       1.000
          Moynaguri 41.445    43.520  0.398     0.226 0.602    0.202 2.313  0.129       1.000

Table_C1_Engle_Ng_markets
             Market  Sign bias p  Negative size p  Positive size p     F  Joint p
         Alipurduar        0.404            0.795            0.253 0.478    0.698
           Falakata        0.109            0.326            0.344 0.895    0.444
            Dinhata        0.598            0.540            0.562 0.238    0.870
         Mekhliganj        0.918            0.878            0.537 0.148    0.931
          Pundibari        0.377            0.914            0.360 0.433    0.730
Karsiyang(Matigara)        0.392            0.554            0.543 0.810    0.489
           Siliguri        0.559            0.190            0.591 0.795    0.497
           Belacoba        0.287            0.938            0.180 0.739    0.530
           Dhupguri        0.045            0.637            0.091 1.628    0.183
   Jalpaiguri Sadar        0.630            0.949            0.295 0.368    0.776
          Moynaguri        0.187            0.421            0.911 0.820    0.484

Edges: 55, mean weight: 0.431

Table_5_eigenvector_centrality
                     Centrality
Market                         
Jalpaiguri Sadar         0.3835
Belacoba                 0.3829
Moynaguri                0.3825
Dhupguri                 0.3814
Falakata                 0.2728
Alipurduar               0.2540
Dinhata                  0.2490
Siliguri                 0.2386
Karsiyang(Matigara)      0.2293
Mekhliganj               0.2284
Pundibari                0.2277

Centrality_without_GARCH
                     Centrality
Market                         
Belacoba                 0.3865
Moynaguri                0.3856
Jalpaiguri Sadar         0.3851
Dhupguri                 0.3816
Falakata                 0.2647
Siliguri                 0.2614
Alipurduar               0.2535
Dinhata                  0.2314
Pundibari                0.2288
Mekhliganj               0.2262
Karsiyang(Matigara)      0.2200

Table_6_Granger_degrees
                     Out  In  Net
Market                           
Alipurduar            10   4    6
Mekhliganj            10   8    2
Falakata               9   6    3
Belacoba               8   3    5
Dhupguri               8   3    5
Moynaguri              7   3    4
Jalpaiguri Sadar       6   5    1
Dinhata                4   9   -5
Karsiyang(Matigara)    3   9   -6
Pundibari              3  10   -7
Siliguri               2  10   -8
Significant links: 70 of 110 (unadjusted p < 0.05: 74)

Table_7_market_tiers
                             Tier  Centrality  Out  In  Net
Market                                                     
Jalpaiguri Sadar        Exporters      0.3835    6   5    1
Belacoba                Exporters      0.3829    8   3    5
Moynaguri               Exporters      0.3825    7   3    4
Dhupguri                Exporters      0.3814    8   3    5
Falakata             Intermediate      0.2728    9   6    3
Alipurduar           Intermediate      0.2540   10   4    6
Mekhliganj           Intermediate      0.2284   10   8    2
Dinhata                    Takers      0.2490    4   9   -5
Siliguri                   Takers      0.2386    2  10   -8
Karsiyang(Matigara)        Takers      0.2293    3   9   -6
Pundibari                  Takers      0.2277    3  10   -7

Number_of_tiers
 Tiers  Silhouette                                                                                                                                 Members
     2       0.578   Dinhata, Pundibari, Karsiyang(Matigara), Siliguri | Alipurduar, Falakata, Mekhliganj, Belacoba, Dhupguri, Jalpaiguri Sadar, Moynaguri
     3       0.737  Dinhata, Pundibari, Karsiyang(Matigara), Siliguri | Alipurduar, Falakata, Mekhliganj | Belacoba, Dhupguri, Jalpaiguri Sadar, Moynaguri
     4       0.668 Dinhata, Pundibari, Karsiyang(Matigara), Siliguri | Alipurduar, Falakata, Mekhliganj | Belacoba, Dhupguri, Moynaguri | Jalpaiguri Sadar

Networks_without_imputed_values
                             Tier  Centrality  Out  In  Net
Market                                                     
Belacoba                Exporters       0.390    6   3    3
Jalpaiguri Sadar        Exporters       0.388    5   3    2
Moynaguri               Exporters       0.387    5   3    2
Dhupguri                Exporters       0.384    5   2    3
Mekhliganj           Intermediate       0.256    7   7    0
Alipurduar           Intermediate       0.248   10   1    9
Falakata             Intermediate       0.240    9   1    8
Dinhata                    Takers       0.265    4   7   -3
Siliguri                   Takers       0.241    2  10   -8
Karsiyang(Matigara)        Takers       0.213    2   9   -7
Pundibari                  Takers       0.203    1  10   -9
Weeks without imputation: 155, significant links: 56

Weeks 1-216: 216 weeks, 60 significant links

Monthly means removed: 271 weeks, 58 significant links

Before 23 April 2023: 118 weeks, 33 significant links

From 23 April 2023: 153 weeks, 59 significant links


Table_8_forecasts
      Series        Forecast  RMSE   MAE  RMSE/mean  RMSE/SD  DM vs HM  p vs HM  DM N vs t  p N vs t
        Full    Normal GARCH 3.888 2.337      0.774    1.065     0.414    0.680      0.852     0.398
        Full Student-t GARCH 3.869 2.337      0.771    1.059     0.355    0.724        NaN       NaN
        Full Historical mean 3.754 2.988      0.748    1.028       NaN      NaN        NaN       NaN
        Full     Random walk 4.312 3.000      0.859    1.181     0.867    0.390        NaN       NaN
   Exporters    Normal GARCH 1.480 1.051      0.859    1.158     2.858    0.006      2.569     0.013
   Exporters Student-t GARCH 1.220 0.919      0.708    0.954    -1.366    0.178        NaN       NaN
   Exporters Historical mean 1.331 0.990      0.772    1.041       NaN      NaN        NaN       NaN
   Exporters     Random walk 1.396 1.073      0.810    1.092     0.495    0.623        NaN       NaN
Intermediate    Normal GARCH 2.808 2.055      0.734    1.036    -1.937    0.058      0.294     0.770
Intermediate Student-t GARCH 2.793 2.094      0.731    1.031    -2.345    0.023        NaN       NaN
Intermediate Historical mean 3.258 2.737      0.852    1.203       NaN      NaN        NaN       NaN
Intermediate     Random walk 3.696 2.561      0.967    1.364     0.813    0.420        NaN       NaN
      Takers    Normal GARCH 5.554 3.612      1.205    0.900    -1.158    0.252      0.032     0.975
      Takers Student-t GARCH 5.551 3.621      1.204    0.899    -0.992    0.326        NaN       NaN
      Takers Historical mean 6.171 4.337      1.338    0.999       NaN      NaN        NaN       NaN
      Takers     Random walk 6.607 3.676      1.433    1.070     0.321    0.750        NaN       NaN

Persistence_weeks_1_216
      Series   Dist  alpha+beta
        Full normal      0.5579
        Full      t      0.6132
   Exporters normal      0.9995
   Exporters      t      1.0000
Intermediate normal      0.7439
Intermediate      t      0.9012
      Takers normal      0.7825
      Takers      t      0.8329

Conditional_mean_forecasts
      Series   Dist  RMSE  RMSE HM  DM vs HM     p
        Full normal 3.550    3.754    -0.628 0.532
        Full      t 3.518    3.754    -0.748 0.458
   Exporters normal 1.225    1.331    -1.005 0.319
   Exporters      t 1.302    1.331    -0.303 0.763
Intermediate normal 3.052    3.258    -1.644 0.106
Intermediate      t 2.750    3.258    -2.965 0.005
      Takers normal 5.570    6.171    -0.876 0.385
      Takers      t 5.584    6.171    -1.038 0.304

Table_A2_rolling_windows
      Series   Dist  alpha mean  alpha std  beta mean  beta std  alpha+beta mean  alpha+beta std  nu mean  nu std
        Full normal       0.200      0.034      0.352     0.041            0.553           0.026      NaN     NaN
        Full      t       0.225      0.039      0.410     0.028            0.635           0.025    8.836   4.293
   Exporters normal       0.045      0.089      0.862     0.185            0.907           0.145      NaN     NaN
   Exporters      t       0.496      0.132      0.502     0.130            0.999           0.007    2.567   0.203
Intermediate normal       0.280      0.156      0.579     0.213            0.860           0.091      NaN     NaN
Intermediate      t       0.205      0.053      0.718     0.047            0.923           0.034    3.270   0.346
      Takers normal       0.372      0.069      0.532     0.016            0.904           0.063      NaN     NaN
      Takers      t       0.429      0.055      0.498     0.022            0.927           0.044    3.603   0.303

Forecasts_with_and_without_tiers
        Tier   Dist  RMSE tier model  RMSE rescaled Full model     DM     p
   Exporters normal            1.480                     1.643 -3.717 0.000
Intermediate normal            2.808                     2.815 -0.054 0.957
      Takers normal            5.554                     6.172 -1.047 0.300
   Exporters      t            1.220                     1.642 -3.232 0.002
Intermediate      t            2.793                     2.818 -0.180 0.858
      Takers      t            5.551                     6.143 -0.891 0.377

Sampling_error
      Series  Markets  df  Weekly relative SE (%)  Mean  SE of mean
        Full       11  10                   22.62  5.89        0.32
   Exporters        4   3                   42.20  1.37        0.15
Intermediate        3   2                   52.27  5.46        0.37
      Takers        4   3                   42.20  5.23        0.42

Structural_breaks
      Series  sup-F     p Break date  Mean before  Mean after  sup-F variance  p variance Variance break date
 Mean return  2.260 0.871 2023-11-12        0.291      -0.833           2.412       0.644          2025-01-12
        Full  8.058 0.110 2025-06-08        6.224       4.044           2.727       0.593          2025-06-15
   Exporters  1.869 0.882 2023-02-12        1.112       1.537           7.502       0.139          2022-01-09
Intermediate 12.919 0.000 2023-04-23        7.130       4.174           9.419       0.024          2022-12-04
      Takers  8.726 0.258 2025-06-08        5.698       2.687           4.302       0.384          2025-03-23
