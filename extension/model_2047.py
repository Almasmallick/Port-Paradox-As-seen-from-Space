"""Long-range (FY2046-47) cargo scenarios for the 12 major ports. New extension module; reads, never writes, existing project outputs.
Data: BPS 2024-25 Table 3.2.1 (major-port total, FY1991-92..FY2024-25, PDF p179), A1 commodity mix FY2024-25,
MoPSW March-2026 bulletin (FY2025-26 provisional, check only). Models: statsmodels (OLS log-trend, damped Holt on log, ARIMA(0,1,1)+drift on log).
Run: set MKL_THREADING_LAYER=SEQUENTIAL; E:\\tools\\conda-envs\\portparadox\\python.exe -I model_2047.py
"""
import os, warnings
import numpy as np, pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.arima.model import ARIMA
warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, "..", "tables")

TOTAL = [156.64, 166.50, 179.02, 195.89, 215.21, 227.26, 251.66, 251.74, 271.97, 281.13, 287.58, 313.55, 344.80, 383.76,
         423.57, 463.78, 519.31, 530.80, 561.09, 570.09, 560.19, 545.83, 555.49, 581.34, 605.89, 648.47, 679.47, 699.17,
         704.93, 672.68, 720.05, 784.30, 819.29, 854.86]  # BPS 2024-25 T3.2.1 'Overseas & Coastal Total', MT
FY0 = 1991
fy = [f"FY{y}-{str(y + 1)[2:]}" for y in range(FY0, FY0 + len(TOTAL))]
assert fy[-1] == "FY2024-25" and abs(TOTAL[-1] - 854.86) < 1e-9
y = pd.Series(np.log(TOTAL), index=range(FY0, FY0 + len(TOTAL)))
PROV_FY26 = 914.73  # MoPSW March-2026 bulletin, provisional
H = 2046 - 2024   # FY2025-26 .. FY2046-47 = 22 steps


def fit_forecast(series, h, sims=2000, seed=1):
    """Return dict model -> (central, lo80, hi80) arrays in MT."""
    out, t = {}, np.arange(len(series))
    X = sm.add_constant(t); ols = sm.OLS(series.values, X).fit()
    Xf = sm.add_constant(np.arange(len(series), len(series) + h), has_constant="add")
    pr = ols.get_prediction(Xf).summary_frame(alpha=0.20)
    out["Log-linear trend"] = (np.exp(pr["mean"]), np.exp(pr["obs_ci_lower"]), np.exp(pr["obs_ci_upper"]))
    ets = ExponentialSmoothing(series.values, trend="add", damped_trend=True).fit(optimized=True)
    sim = ets.simulate(h, repetitions=sims, error="add", random_state=seed)
    out["Damped trend (ETS)"] = (np.exp(ets.forecast(h)), np.exp(np.percentile(sim, 10, axis=1)), np.exp(np.percentile(sim, 90, axis=1)))
    ar = ARIMA(series.values, order=(0, 1, 1), trend="t").fit()
    fc = ar.get_forecast(h); ci = fc.conf_int(alpha=0.20)
    out["ARIMA(0,1,1) with drift"] = (np.exp(fc.predicted_mean), np.exp(ci[:, 0]), np.exp(ci[:, 1]))
    return {m: tuple(np.asarray(a, dtype=float) for a in v) for m, v in out.items()}


# 1) Long-horizon backtest: two origins, horizons up to 15 and 10 years
bt = []
for end in (2009, 2014):
    train = y.loc[:end]; test = y.loc[end + 1:]
    res = fit_forecast(train, len(test))
    for m, (c, lo, hi) in res.items():
        act = np.exp(test.values)
        ape = np.abs(c / act - 1) * 100
        bt.append(dict(origin=f"FY{end}-{str(end + 1)[2:]}", model=m, horizon_years=len(test), MAPE_all_h=ape.mean().round(1),
                       APE_final_year=ape[-1].round(1), coverage80_pct=round(100 * np.mean((act >= lo) & (act <= hi)), 0),
                       bias_final_pct=round(100 * (c[-1] / act[-1] - 1), 1)))
bt = pd.DataFrame(bt); bt.to_csv(os.path.join(HERE, "X1_longrange_backtest.csv"), index=False); print(bt.to_string())
score = bt.groupby("model").MAPE_all_h.mean(); central = score.idxmin(); print("central model:", central)

# 2) Final fit on FY1991-92..FY2024-25, forecast to FY2046-47
res = fit_forecast(y, H)
years = [f"FY{y_}-{str(y_ + 1)[2:]}" for y_ in range(2025, 2025 + H)]
fc = pd.DataFrame({"fy": years})
for m, (c, lo, hi) in res.items():
    k = m.split(" ")[0].lower()
    fc[f"{k}_central"], fc[f"{k}_lo80"], fc[f"{k}_hi80"] = np.round(c, 1), np.round(lo, 1), np.round(hi, 1)
fc.to_csv(os.path.join(HERE, "X2_longrange_model_forecasts.csv"), index=False)
check = {m: round(100 * (v[0][0] / PROV_FY26 - 1), 1) for m, v in res.items()}
print("FY2025-26 error vs provisional %:", check)

# 3) Scenario layer on the central model (assumptions labelled in X3 'assumption' column)
c, lo, hi = res[central]; base = 854.86
mix = pd.read_csv(os.path.join(T, "A1_commodity_all_major.csv")).set_index("commodity")["FY2024-25 MT"]
assert abs(mix.sum() - base) < 0.01
coal0, pol0 = mix["Coal"], mix["POL (crude & products)"]
idx = np.arange(1, H + 1); yr = np.arange(2025, 2025 + H)          # yr = FY start year
g = c / base                                                       # central growth factor vs FY2024-25
coal_trend, pol_trend = coal0 * g, pol0 * g                         # trend keeps FY25 shares
k30 = list(yr).index(2029)                                         # FY2029-30
coal_tr = np.where(yr <= 2029, coal_trend, coal_trend[k30] * 0.97 ** (yr - 2029))        # ASSUMED: peak FY30, then -3%/yr
k34, k39 = list(yr).index(2034), list(yr).index(2039)
pol_tr = np.where(yr <= 2034, pol_trend, np.where(yr <= 2039, pol_trend[k34], pol_trend[k34] * 0.985 ** (yr - 2039)))  # ASSUMED: plateau FY35-FY40, then -1.5%/yr
NH3_PER_H2 = 17.031 / 3.024                                        # calculated: tonnes NH3 carrying 1 t H2 (molar masses)
ammonia = np.interp(yr, [2029, 2034, 2046], [0, 0.5 * 5 * NH3_PER_H2, 0.5 * 10 * NH3_PER_H2])  # ASSUMED: half of 5 MMT (FY35) -> 10 MMT H2 (FY47) exported as NH3
transition = c - (coal_trend - coal_tr) - (pol_trend - pol_tr) + ammonia
miv_major_fy30 = 2200 * base / (base + 742.41)                     # MIV 2030 all-port target x FY25 major share (calculated)
r_trend = (c[1:] / c[:-1])
policy = np.empty(H); policy[0] = PROV_FY26
gr = (miv_major_fy30 / PROV_FY26) ** (1 / 4)
for i in range(1, H):
    policy[i] = policy[i - 1] * (gr if yr[i] <= 2029 else r_trend[i - 1])
sc = pd.DataFrame({"fy": years, "S1_trend_central": c.round(1), "S1_lo80": lo.round(1), "S1_hi80": hi.round(1),
                   "S2_energy_transition": transition.round(1), "coal_trend": coal_trend.round(1), "coal_transition": coal_tr.round(1),
                   "pol_trend": pol_trend.round(1), "pol_transition": pol_tr.round(1), "green_ammonia_exports": ammonia.round(1),
                   "S3_policy_target_path": policy.round(1)})
cap_major_fy26 = 1728.0; cap_all_fy26 = 2818.0; makv_all_2047 = 10000.0
cap_major_2047 = makv_all_2047 * cap_major_fy26 / cap_all_fy26      # ASSUMED: major ports keep their FY26 share of all-port capacity
sc["capacity_static_1728"] = cap_major_fy26
sc.to_csv(os.path.join(HERE, "X3_2047_scenarios.csv"), index=False)
last = sc.iloc[-1]
summ = pd.DataFrame([
    dict(scenario="S1 Trend (central model: " + central + ")", fy2029_30=sc.S1_trend_central.iloc[k30], fy2046_47=last.S1_trend_central,
         range80=f"{last.S1_lo80:.0f}-{last.S1_hi80:.0f}", util_static_cap_pct=round(100 * last.S1_trend_central / cap_major_fy26),
         util_makv_cap_pct=round(100 * last.S1_trend_central / cap_major_2047), basis="model"),
    dict(scenario="S2 Energy transition + green ammonia", fy2029_30=sc.S2_energy_transition.iloc[k30], fy2046_47=last.S2_energy_transition,
         range80="", util_static_cap_pct=round(100 * last.S2_energy_transition / cap_major_fy26),
         util_makv_cap_pct=round(100 * last.S2_energy_transition / cap_major_2047), basis="model + assumptions"),
    dict(scenario="S3 Policy target path (MIV 2030 share, then trend growth)", fy2029_30=sc.S3_policy_target_path.iloc[k30], fy2046_47=last.S3_policy_target_path,
         range80="", util_static_cap_pct=round(100 * last.S3_policy_target_path / cap_major_fy26),
         util_makv_cap_pct=round(100 * last.S3_policy_target_path / cap_major_2047), basis="target + model")])
summ.to_csv(os.path.join(HERE, "X4_2047_summary.csv"), index=False)
print(summ.to_string()); print("major-port share of MAKV 2047 capacity (assumed):", round(cap_major_2047))
pd.DataFrame([dict(item=k, value=v) for k, v in {
    "central_model": central, "FY2025-26 error vs provisional (central) %": check[central], "NH3_per_H2_t": round(NH3_PER_H2, 3),
    "MIV 2030 major-port implied MT": round(miv_major_fy30, 1), "major capacity 2047 if FY26 share kept (MTPA)": round(cap_major_2047),
    "coal FY25 MT": coal0, "POL FY25 MT": pol0}.items()]).to_csv(os.path.join(HERE, "X5_2047_parameters.csv"), index=False)
