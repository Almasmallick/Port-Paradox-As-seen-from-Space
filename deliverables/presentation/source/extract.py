import pandas as pd, json, sys
T="outputs/tables/"
P=pd.read_csv(T+"port_year_panel.csv")
fy=lambda s:s.str[2:]  # 'FY2010-11' -> '2010-11'
a=P[P.entity=="ALL"].set_index("fy")
d={}
d["years"]=[f"{x[4:6]}-{x[7:9]}" for x in a.index]
d["major"]=a.cargo_handled.round(1).tolist()
if "INDIA" in set(P.entity):
    i=P[P.entity=="INDIA"].set_index("fy").cargo_handled.reindex(a.index)
    d["nonmajor"]=(i-a.cargo_handled).round(1).tolist()
    d["share"]=(a.cargo_handled/i*100).round(1).tolist()
t=pd.read_csv(T+"A2_TRT_trends.csv"); t=t[t.entity=="ALL"]
d["trt"]={r.fy:[r.period,r.trt_hours] for r in t.itertuples()}
r=pd.read_csv(T+"B1_revenue_per_tonne.csv"); r=r[r.entity=="SUM12"]
d["rev_real"]=r.rev_per_tonne_real_rs.round(0).tolist()
o=pd.read_csv(T+"B3_operating_ratio.csv"); o=o[o.entity=="ALL"]
d["opratio"]=o.operating_ratio_reported.round(1).tolist()
d["opratio_calc"]=o.operating_ratio_calculated.round(2).tolist()
assert len(d["rev_real"])==15 and abs(d["rev_real"][0]-248)<1 and abs(d["rev_real"][-1]-248)<1
u=pd.read_csv(T+"C1_capacity_utilisation.csv"); u=u[u.fy=="FY2024-25"]
d["util"]=dict(zip(u.entity,u.utilisation_pct.round(0)))
g=pd.read_csv(T+"D2_cargo_growth_agreement.csv")
d["pw"]=g[["geography","CAGR official %","CAGR PortWatch %"]].round(1).values.tolist()
c=pd.read_csv(T+"D2_overseas_cargo_comparison.csv"); c=c[c.geography.isin(["ALL","SYSTEM","TOTAL"])]
d["pw_sys"]=c[["geography","fy","official_overseas_mt","portwatch_trade_mt"]].round(1).values.tolist()
f=pd.read_csv(T+"E3_aggregate_cargo_forecast.csv")
d["fc"]=f[["fy","forecast_mt","lower80_mt","upper80_mt"]].round(1).values.tolist()
w=pd.read_csv(T+"E2_model_accuracy_summary.csv"); d["wape"]=w[w.series.isin(["ALL","SUM12","SYSTEM"])][["series","model","WAPE %","group"]].round(1).values.tolist()
gc=pd.read_csv(T+"A1_growth_contribution.csv"); d["contrib"]=gc[["entity","Δ cargo (MT)","share of total growth %","window"]].round(1).values.tolist()
json.dump(d,open(sys.argv[1],"w"),indent=1,default=str)
# --- v2 additions
d=json.load(open(sys.argv[1]))
t=pd.read_csv(T+"A2_TRT_trends.csv"); t=t[(t.entity=="DPA")&(t.period=="revised")]
d["dpa_trt"]=[[r.fy,round(r.trt_hours,1)] for r in t.itertuples()]
o=pd.read_csv(T+"B3_operating_ratio.csv"); o=o[o.entity=="DPA"]
d["dpa_ratio"]=[[r.fy,round(r.operating_ratio_reported,1)] for r in o.itertuples()]
p=P[(P.fy=="FY2024-25")&P.port_code.notna()&~P.entity.isin(["ALL","INDIA","KDS","HDC"])]
d["cargo25"]=dict(zip(p.entity,p.cargo_handled.round(1)))
e=pd.read_csv(T+"E3_port_cargo_forecasts.csv"); d["e3_cols"]=list(e.columns)
assert d["dpa_trt"][0][1]==61.0 and d["dpa_trt"][-1][1]==125.8
json.dump(d,open(sys.argv[1],"w"),indent=1,default=str)
