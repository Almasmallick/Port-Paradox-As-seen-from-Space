import pandas as pd, json, sys
T="outputs/tables/"; d=json.load(open(sys.argv[1]))
e=pd.read_csv(T+"E3_port_cargo_forecasts.csv"); e=e[e.fy=="FY2029-30"]
d["fc_ports"]=e[["series","model","forecast_mt","lower80_mt","upper80_mt","historical CAGR FY2010-11->FY2024-25 %"]].round(1).values.tolist()
r=pd.read_csv(T+"B1_revenue_per_tonne.csv"); r=r[r.entity=="SUM12"]
d["rev_nom"]=r.rev_per_tonne_nom_rs.round(0).tolist()
assert abs(d["rev_nom"][0]-133)<1 and abs(d["rev_nom"][-1]-248)<1
json.dump(d,open(sys.argv[1],"w"),indent=1,default=str)
print(d["fc_ports"])
