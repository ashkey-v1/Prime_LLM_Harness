# Time-Series Analysis

Respect time ordering and distinguish real changes from sampling artifacts.

## Workflow
1. Inspect timestamps, time zone, daylight-saving handling, sampling frequency, gaps, duplicates and irregular intervals.
2. Plot raw series; inspect trend, seasonality, level shifts, outliers and changing variance.
3. Check autocorrelation and stationarity only as required by the chosen model.
4. Define forecast horizon and operational loss; use simple naive/seasonal-naive baselines.
5. Split chronologically or use rolling-origin validation; prevent future leakage in features and preprocessing.
6. Compare candidate models on identical forecast windows and metrics.
7. Examine residuals, bias, interval coverage and stability across time regimes.
8. Report forecast uncertainty and conditions where the model may fail.

## Rules
- Never randomly shuffle temporal observations for ordinary forecasting validation.
- Do not interpolate across long gaps without justification.
- Align exogenous variables to the time they would actually be available.
- Separate anomaly detection from data errors and known events.
- Do not overfit complex models when a seasonal baseline is competitive.

## Quality gate
Time index validated; leakage prevented; baseline included; residuals and uncertainty checked; forecast horizon explicit.
