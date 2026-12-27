"""Khảo sát quan hệ giữa đặc trưng và giá trên tập train. Ghi bảng ra ket_qua/khao_sat_*.csv."""
import os
import sys

import numpy as np
import pandas as pd

from chung import DU_LIEU, KET_QUA, LOAI, SO

sys.stdout.reconfigure(encoding="utf-8")
tq, thang, tang, mo_ta = [], [], [], []
for t in LOAI:
    d = pd.read_parquet(os.path.join(DU_LIEU, f"{t}_chia.parquet"))
    d = d[d["tap"] == "train"]
    d["ngay"] = (pd.to_datetime(d["published_at"], format="ISO8601") - pd.Timestamp("2025-06-01")).dt.days
    for c in SO[t]:
        x = d[[c, "price", "gia_m2"]].dropna()
        tq.append({"loai": t, "dac_trung": c, "so_tin": len(x), "voi_gia": x[c].corr(x["price"], method="spearman"), "voi_gia_m2": x[c].corr(x["gia_m2"], method="spearman")})
    g = d.assign(thang=d["published_at"].str[:7]).groupby(["province_name", "thang"])["gia_m2"].agg(["median", "size"]).reset_index()
    thang.append(g.assign(loai=t))
    if t == "nha":
        x = d[d["floor_count"].between(1, 8)]
        tang.append(x.groupby("floor_count").agg(so_tin=("price", "size"), gia_ty=("gia_ty", "median"), gia_m2=("gia_m2", "median")).reset_index())
    for c in ["gia_ty", "area", "gia_m2"] + [c for c in SO[t] if c not in ("area", "ngay")]:
        q = d[c].dropna()
        mo_ta.append({"loai": t, "cot": c, "so_tin": len(q), "tb": q.mean(), "q1": q.quantile(.25), "trung_vi": q.median(), "q3": q.quantile(.75), "nho_nhat": q.min(), "lon_nhat": q.max()})
    print(t, "| lệch phải: giá", round(d["price"].skew(), 1), "log giá", round(np.log(d["price"]).skew(), 2))
for ten, x in (("tuong_quan", pd.DataFrame(tq)), ("thang", pd.concat(thang)), ("so_tang", pd.concat(tang)), ("mo_ta", pd.DataFrame(mo_ta))):
    x.to_csv(os.path.join(KET_QUA, f"khao_sat_{ten}.csv"), index=False)
    print("\n##", ten)
    print((x.pivot_table(index=["loai", "province_name"], columns="thang", values="median", sort=False) if ten == "thang" else x).round(2).to_string())
