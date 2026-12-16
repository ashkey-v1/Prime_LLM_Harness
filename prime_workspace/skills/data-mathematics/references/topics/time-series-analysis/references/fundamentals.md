# Time-Series Analysis Fundamentals

## Time index integrity
Normalize timezone consistently, sort timestamps, detect duplicates and quantify missing intervals. Understand daylight-saving shifts, irregular sampling and clock drift.

## Decomposition
Separate trend, seasonal structure, cyclical behavior and residual variation where appropriate. Seasonal patterns require enough repeated cycles to estimate reliably.

## Stationarity and dependence
Inspect autocorrelation and structural changes. Differencing or transformations may help some models but can remove meaningful level information; document inverse transformations.

## Leakage-safe validation
Use chronological holdouts or rolling-origin evaluation. Fit scaling, imputation, feature selection and decomposition only on training windows. Align external predictors to when they would actually be known.

## Forecast evaluation
Compare naive and seasonal-naive baselines. Use metrics suited to scale and error cost; MAPE is unstable near zero. Examine bias, residual structure and interval coverage.

## Anomaly interpretation
Distinguish sensor faults, missing data, expected events and genuine process changes. Flag anomalies for context rather than automatically deleting them.
