"""Chạy lần lượt các thí nghiệm. Mỗi lượt xong được ghi ngay vào ket_qua/, chạy lại thì bỏ qua lượt đã có.

    python thi_nghiem/chay.py kfold tham_so dac_trung hoc_dan moc_gia
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd

from chung import (CHU, CHU_THEM, DU_LIEU, KET_QUA, KHU, LOAI, SO, SO_THEM, baseline, catboost, cham, chia_vong, doan_cat, doc,
                   tuyen_tinh)

sys.stdout.reconfigure(encoding="utf-8")


class So:
    """Sổ kết quả: một file CSV, khóa là các cột mô tả lượt chạy."""

    def __init__(self, ten, khoa):
        self.f, self.khoa = os.path.join(KET_QUA, ten + ".csv"), khoa
        self.dong = pd.read_csv(self.f).to_dict("records") if os.path.exists(self.f) else []
        self.co = {tuple(str(r[k]) for k in khoa) for r in self.dong}

    def da_co(self, *k):
        return tuple(map(str, k)) in self.co

    def ghi(self, **r):
        self.dong.append(r)
        self.co.add(tuple(str(r[k]) for k in self.khoa))
        pd.DataFrame(self.dong).to_csv(self.f, index=False)
        print(time.strftime("%H:%M:%S"), {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)


def kfold():
    so = So("kfold", ["loai", "vong", "model"])
    for t in LOAI:
        if all(so.da_co(t, v, "CatBoost") for v in range(1, 6)):
            continue
        d = doc(t)
        d = d[d["tap"] != "test"].reset_index(drop=True)
        vong = chia_vong(d, KHU[t], 5)
        for v in range(5):
            if so.da_co(t, v + 1, "CatBoost"):
                continue
            hoc, thi, b = d[vong != v], d[vong == v], time.time()
            so.ghi(loai=t, vong=v + 1, model="Baseline", **cham(thi["price"], baseline(hoc, thi, KHU[t])))
            so.ghi(loai=t, vong=v + 1, model="Hồi quy tuyến tính", **cham(thi["price"], tuyen_tinh(hoc, [thi], SO[t], CHU[t], True)[0]))
            m = catboost(hoc, SO[t], CHU[t], 2000)
            so.ghi(loai=t, vong=v + 1, model="CatBoost", **cham(thi["price"], doan_cat(m, thi, SO[t], CHU[t])), giay=round(time.time() - b))


def dac_trung():
    """Bớt hoặc thêm từng nhóm cột, học trên train, chấm trên valid, 1.000 cây."""
    so = So("dac_trung", ["loai", "cau_hinh"])
    for t in LOAI:
        d = doc(t)
        train, valid = d[d["tap"] == "train"], d[d["tap"] == "valid"]
        S, C = SO[t], CHU[t]
        bo = lambda *x: ([c for c in S if c not in x], [c for c in C if c not in x])
        ch = {"Đủ đặc trưng": (S, C), "Bỏ diện tích": bo("area"), "Bỏ vị trí": (S, []), "Bỏ ngày đăng": bo("ngay")}
        if t == "chung_cu":
            ch |= {"Bỏ tên dự án": bo("du_an"), "Bỏ quận, phường": bo("quan", "phuong"), "Bỏ số phòng": bo("bedroom_count", "bathroom_count")}
        elif t == "nha":
            ch |= {"Bỏ phường": bo("phuong"), "Bỏ số phòng": bo("bedroom_count", "bathroom_count"), "Bỏ số tầng": bo("floor_count"), "Bỏ mặt tiền": bo("frontage_width")}
        else:
            ch |= {"Bỏ phường": bo("phuong"), "Bỏ mặt tiền": bo("frontage_width")}
        ch["Thêm tên đường"] = (S, C + ["duong"])
        ch["Thêm tất cả cột để dành"] = (S + SO_THEM[t], C + CHU_THEM[t])
        for ten, (s, c) in ch.items():
            if not so.da_co(t, ten):
                b = time.time()
                m = catboost(train, s, c, 1000)
                so.ghi(loai=t, cau_hinh=ten, so_cot=len(s) + len(c), **cham(valid["price"], doan_cat(m, valid, s, c)), giay=round(time.time() - b))


def tham_so():
    """Tìm ngẫu nhiên 8 cấu hình, 3-fold trên mẫu 100.000 tin của train, 1.000 cây."""
    so = So("tham_so", ["loai", "depth", "learning_rate", "l2_leaf_reg", "vong"])
    boc = np.random.default_rng(42)
    luoi = [(d, lr, l2) for d in (6, 8, 10) for lr in (0.05, 0.1, 0.2) for l2 in (1, 3, 10)]
    chon = [(8, 0.1, 3)] + [luoi[i] for i in boc.permutation(len(luoi)) if luoi[i] != (8, 0.1, 3)][:7]
    for t in LOAI:
        d = doc(t)
        d = d[d["tap"] == "train"]
        d = d.sample(min(100_000, len(d)), random_state=42).reset_index(drop=True)
        vong = chia_vong(d, KHU[t], 3)
        for depth, lr, l2 in chon:
            for v in range(3):
                if so.da_co(t, depth, lr, l2, v + 1):
                    continue
                b, thi = time.time(), d[vong == v]
                m = catboost(d[vong != v], SO[t], CHU[t], 1000, depth=depth, learning_rate=lr, l2_leaf_reg=l2)
                so.ghi(loai=t, depth=depth, learning_rate=lr, l2_leaf_reg=l2, vong=v + 1, **cham(thi["price"], doan_cat(m, thi, SO[t], CHU[t])), giay=round(time.time() - b))


def hoc_dan():
    """Đường cong học: tăng dần số tin train, chấm trên train và valid, 1.000 cây."""
    so = So("hoc_dan", ["loai", "phan_tram"])
    for t in LOAI:
        d = doc(t)
        train, valid = d[d["tap"] == "train"], d[d["tap"] == "valid"]
        for p in (5, 10, 25, 50, 100):
            if so.da_co(t, p):
                continue
            x = train.sample(frac=p / 100, random_state=42)
            m = catboost(x, SO[t], CHU[t], 1000)
            k = x.sample(min(len(x), len(valid)), random_state=1)
            a, b = cham(k["price"], doan_cat(m, k, SO[t], CHU[t])), cham(valid["price"], doan_cat(m, valid, SO[t], CHU[t]))
            so.ghi(loai=t, phan_tram=p, so_tin=len(x), MAPE_train=a["MAPE"], MAPE_valid=b["MAPE"], MdAPE_train=a["MdAPE"], MdAPE_valid=b["MdAPE"])


def moc_gia():
    """Đổi độ rộng mốc lọc giá (2, 3, 4 bước). Học trên train theo từng mốc, chấm trên cùng một tập valid (mốc chặt nhất)."""
    so = So("moc_gia", ["loai", "so_buoc"])
    from chung import COT_CAN, tao_dac_trung
    COT_SO = ["province_name", "district_name", "ward_name", "street_name", "project_name", "price", "area", "bedroom_count", "bathroom_count", "floor_count", "frontage_width"]
    for t in LOAI:
        if all(so.da_co(t, k) for k in (2, 3, 4)):
            continue
        d = pd.read_parquet(os.path.join(DU_LIEU, f"{t}.parquet"))
        d = d[d["price"] > 0].sort_values("published_at")
        d[COT_SO[:5]] = d[COT_SO[:5]].fillna("")
        d = d.drop_duplicates(COT_SO)
        d["gia_m2"] = d["price"] / d["area"] / 1e6
        q1, q3 = d["gia_m2"].quantile([0.25, 0.75])
        moc = {k: (q1 / (q3 / q1) ** k, q3 * (q3 / q1) ** k) for k in (2, 3, 4)}
        tap = pd.read_parquet(os.path.join(DU_LIEU, f"{t}_chia.parquet"), columns=["ma_tin", "tap"]).set_index("ma_tin")["tap"]
        d["tap"] = d["ma_tin"].map(tap).fillna("train")       # tin chỉ có ở mốc lỏng thì vào train, không đụng valid và test
        d = tao_dac_trung(d[d["gia_m2"].between(*moc[4])])
        valid = d[(d["tap"] == "valid") & d["gia_m2"].between(*moc[2])]
        for k in (2, 3, 4):
            if so.da_co(t, k):
                continue
            train = d[(d["tap"] == "train") & d["gia_m2"].between(*moc[k])]
            m = catboost(train, SO[t], CHU[t], 1000)
            so.ghi(loai=t, so_buoc=k, moc_duoi=moc[k][0], moc_tren=moc[k][1], so_train=len(train), so_valid=len(valid), **cham(valid["price"], doan_cat(m, valid, SO[t], CHU[t])))


if __name__ == "__main__":
    for viec in sys.argv[1:]:
        print("=====", viec, time.strftime("%H:%M:%S"), flush=True)
        globals()[viec]()
    print("XONG", time.strftime("%H:%M:%S"), flush=True)
