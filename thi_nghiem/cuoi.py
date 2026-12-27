"""Huấn luyện và chấm model cuối, rồi lưu model gọn cho demo.

Siêu tham số lấy theo MAPE trung bình 3-fold trên tập train (tham_so.csv), bộ đặc trưng lấy theo MAPE trên tập valid
(dac_trung.csv). Tập test không tham gia chọn. Đã có kết quả của loại nào thì bỏ qua loại đó.

    python thi_nghiem/cuoi.py            chạy thật
    python thi_nghiem/cuoi.py thu D:/tam chạy thử trên mẫu nhỏ, ghi ra thư mục khác
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd

import chung
from chung import CHU, CHU_THEM, DU_LIEU, KET_QUA, KHU, LOAI, SO, SO_THEM, baseline, catboost, cham, doan_cat, doc, tuyen_tinh

sys.stdout.reconfigure(encoding="utf-8")
THU = len(sys.argv) > 1 and sys.argv[1] == "thu"
RA = sys.argv[2] if THU else KET_QUA
SO_CAY, CAY_DEMO = (60, 30) if THU else (6000, 1500)


def chon_cau_hinh(t):
    p = pd.read_csv(os.path.join(KET_QUA, "tham_so.csv"))
    p = p[p["loai"] == t].groupby(["depth", "learning_rate", "l2_leaf_reg"])["MAPE"].mean().idxmin()
    f = pd.read_csv(os.path.join(KET_QUA, "dac_trung.csv"))
    f = f[(f["loai"] == t) & f["cau_hinh"].isin(["Đủ đặc trưng", "Thêm tên đường", "Thêm tất cả cột để dành"])]
    ten = f.loc[f["MAPE"].idxmin(), "cau_hinh"]
    so, chu = {"Đủ đặc trưng": (SO[t], CHU[t]), "Thêm tên đường": (SO[t], CHU[t] + ["duong"]),
               "Thêm tất cả cột để dành": (SO[t] + SO_THEM[t], CHU[t] + CHU_THEM[t])}[ten]
    return ten, so, chu, {"depth": int(p[0]), "learning_rate": float(p[1]), "l2_leaf_reg": float(p[2])}


def ghi_them(ten, bang, t):
    f = os.path.join(RA, ten)
    cu = pd.read_csv(f) if os.path.exists(f) else None
    if cu is not None:
        bang = pd.concat([cu[cu["loai"] != t], bang])
    bang.to_csv(f, index=False)


def mot_loai(t):
    b = time.time()
    if THU:
        ten, so, chu, p = "thử", SO[t] + SO_THEM[t], CHU[t] + CHU_THEM[t], {"depth": 6}
    else:
        ten, so, chu, p = chon_cau_hinh(t)
    print(time.strftime("%H:%M:%S"), t, ten, so + chu, p, flush=True)
    d = doc(t)
    if THU:
        d = d.sample(20000, random_state=1)
    train, valid, test = (d[d["tap"] == x] for x in ("train", "valid", "test"))
    m = catboost(train, so, chu, SO_CAY, valid, 200, **p)
    print(time.strftime("%H:%M:%S"), "xong CatBoost, số cây:", m.tree_count_, flush=True)

    k = train.sample(min(len(train), len(test)), random_state=1)
    tt = tuyen_tinh(train, [k, valid, test], so, chu, True)
    dong, du_doan = [], None
    chua_gap = ~test["can"].isin(train["can"])
    for i, (tap, x) in enumerate([("train", k), ("valid", valid), ("test", test)]):
        doan = {"Baseline": baseline(train, x, KHU[t]), "Hồi quy tuyến tính": tt[i], "CatBoost": doan_cat(m, x, so, chu)}
        for ten_m, y in doan.items():
            dong.append({"loai": t, "tap": tap, "model": ten_m, "so_tin": len(x), **cham(x["price"], y)})
            if tap == "test":
                c = chua_gap.to_numpy()
                dong.append({"loai": t, "tap": "test, căn chưa gặp", "model": ten_m, "so_tin": int(c.sum()), **cham(x["price"][c], y[c])})
        if tap == "test":
            du_doan = pd.DataFrame({"loai": t, "ma_tin": x["ma_tin"].to_numpy(), "thanh_pho": x["thanh_pho"].astype(str).to_numpy(),
                                    "area": x["area"].to_numpy(), "price": x["price"].to_numpy(), "chua_gap": chua_gap.to_numpy(),
                                    "o_trong": (x[so].isna().sum(axis=1) + (x[chu].astype(str).apply(lambda s: s.str.endswith("không rõ"))).sum(axis=1)).to_numpy(),
                                    "baseline": doan["Baseline"], "tuyen_tinh": doan["Hồi quy tuyến tính"], "catboost": doan["CatBoost"]})
    ghi_them("diem_cuoi.csv", pd.DataFrame(dong), t)
    du_doan.to_parquet(os.path.join(RA, f"du_doan_cuoi_{t}.parquet"), index=False)
    ls = m.get_evals_result()
    ls = pd.DataFrame({"loai": t, "cay": np.arange(1, len(ls["learn"]["RMSE"]) + 1), "train": ls["learn"]["RMSE"], "valid": ls["validation"]["RMSE"]})
    ghi_them("lich_su_cuoi.csv", ls[(ls["cay"] % 10 == 0) | (ls["cay"] == 1)], t)
    ghi_them("do_quan_trong_cuoi.csv", pd.DataFrame({"loai": t, "dac_trung": so + chu, "phan_tram": m.get_feature_importance()}), t)

    # Model gọn cho demo: ít cây hơn, không ghép các cột chữ với nhau nên file nhỏ
    g = catboost(train, so, chu, CAY_DEMO, valid, 200, **(p | {"max_ctr_complexity": 1}))
    g.save_model(os.path.join(RA, f"demo_{t}.cbm"))
    y = doan_cat(g, valid, so, chu)
    ti_le = (valid["price"] / y).quantile([0.1, 0.9])
    f = os.path.join(RA, "demo.json")
    ch = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
    ch[t] = {"so": so, "chu": chu, "bo_dac_trung": ten, "tham_so": p, "so_cay_cuoi": m.tree_count_, "so_cay_demo": g.tree_count_,
             "ti_le_10": float(ti_le.iloc[0]), "ti_le_90": float(ti_le.iloc[1]), "MAPE_valid_demo": cham(valid["price"], y)["MAPE"],
             "MB_demo": round(os.path.getsize(os.path.join(RA, f"demo_{t}.cbm")) / 1e6, 1), "giay": round(time.time() - b)}
    json.dump(ch, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(pd.DataFrame(dong).round(2).to_string(), "\n", ch[t], flush=True)


def bang_demo():
    """Danh sách địa chỉ để chọn trong demo và các tin train để hiện tin tương tự."""
    dc, tin = [], []
    c = ["province_name", "district_name", "ward_name", "street_name", "project_name"]
    for t in LOAI:
        d = pd.read_parquet(os.path.join(DU_LIEU, f"{t}_chia.parquet"), columns=c + ["area", "price", "tap"])
        d = d[d["tap"] == "train"].assign(loai=t)
        d[c] = d[c].astype(object).where(d[c].notna(), "").astype(str)
        dc.append(d[["loai"] + c].drop_duplicates())
        tin.append(d[["loai"] + c + ["area", "price"]].sample(min(len(d), 60000), random_state=1))
    pd.concat(dc).to_parquet(os.path.join(RA, "demo_dia_chi.parquet"), index=False)
    pd.concat(tin).to_parquet(os.path.join(RA, "demo_tin.parquet"), index=False)


if __name__ == "__main__":
    bang_demo()
    for t in LOAI:
        f = os.path.join(RA, "demo.json")
        if not THU and os.path.exists(f) and t in json.load(open(f, encoding="utf-8")):
            continue
        mot_loai(t)
    print("XONG", time.strftime("%H:%M:%S"), flush=True)
