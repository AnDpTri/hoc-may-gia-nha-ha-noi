"""In gọn các bảng kết quả để đọc và đưa vào báo cáo."""
import json
import os
import sys

import numpy as np
import pandas as pd

from chung import KET_QUA, LOAI

sys.stdout.reconfigure(encoding="utf-8")


def doc(f):
    f = os.path.join(KET_QUA, f)
    return pd.read_csv(f) if os.path.exists(f) else None


d = doc("kfold.csv")
print("## 5-fold: trung bình và độ lệch chuẩn")
print(d.groupby(["loai", "model"], sort=False)[["MAPE", "MdAPE", "MAE_ty"]].agg(["mean", "std"]).round(2).to_string())
d = doc("dac_trung.csv")
if d is not None:
    d["doi"] = d["MAPE"] - d["loai"].map(d[d["cau_hinh"] == "Đủ đặc trưng"].set_index("loai")["MAPE"])
    print("\n## Đặc trưng (valid)\n", d[["loai", "cau_hinh", "so_cot", "MAPE", "MdAPE", "doi", "giay"]].round(2).to_string())
d = doc("tham_so.csv")
if d is not None:
    g = d.groupby(["loai", "depth", "learning_rate", "l2_leaf_reg"], sort=False).agg(MAPE=("MAPE", "mean"), lech=("MAPE", "std"), MdAPE=("MdAPE", "mean"), giay=("giay", "mean"), vong=("vong", "size")).reset_index()
    print("\n## Siêu tham số (3-fold)\n", g.sort_values(["loai", "MAPE"]).round(3).to_string())
for f in ("hoc_dan.csv", "moc_gia.csv", "diem_cuoi.csv", "do_quan_trong_cuoi.csv"):
    d = doc(f)
    if d is not None:
        print("\n##", f, "\n", d.round(2).to_string())
f = os.path.join(KET_QUA, "demo.json")
if os.path.exists(f):
    print("\n## demo.json\n", json.dumps(json.load(open(f, encoding="utf-8")), ensure_ascii=False, indent=0))
if all(os.path.exists(os.path.join(KET_QUA, f"du_doan_cuoi_{t}.parquet")) for t in LOAI):
    print("\n## Phân tích lỗi model cuối (test)")
    for t in LOAI:
        d = pd.read_parquet(os.path.join(KET_QUA, f"du_doan_cuoi_{t}.parquet"))
        e = (d["catboost"] - d["price"]).abs() / d["price"] * 100
        lon = d["catboost"] / d["price"]
        ch = (d["baseline"] - d["price"]).abs() / d["price"] * 100 - e
        print("\n", t, len(d), "| trong 10/20/50%:", [round((e <= k).mean() * 100, 1) for k in (10, 20, 50)], "| đoán ≥3 lần:", int((lon >= 3).sum()),
              "MAPE khi bỏ nhóm này:", round(e[lon < 3].mean(), 2), "| hơn baseline", round(ch.mean(), 2), "±", round(1.96 * ch.std() / np.sqrt(len(ch)), 2))
        print("thành phố", e.groupby(d["thanh_pho"]).mean().round(1).to_dict(), "| ô trống", e.groupby(d["o_trong"]).agg(["mean", "size"]).round(1).to_dict("index"))
        print("10 nhóm giá", e.groupby(pd.qcut(d["price"].rank(method="first"), 10, labels=False)).mean().round(1).tolist(), "| độ lệch giữa",
              ((lon - 1) * 100).groupby(pd.qcut(d["price"].rank(method="first"), 10, labels=False)).median().round(1).tolist())
