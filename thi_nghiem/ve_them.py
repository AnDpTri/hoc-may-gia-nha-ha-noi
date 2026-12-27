"""Hình 18 đến 23: bản đồ nhiệt, biểu đồ hộp, phân bố sai số và so sánh các mô hình.

    python thi_nghiem/ve_them.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from chung import DU_LIEU, KET_QUA, LOAI
from ve_ket_qua import CAM, LA, MAU_LOAI, TEN, XAM, XANH, don, luu, so, ten_o

TP = {"Hà Nội": "Hà Nội", "Hồ Chí Minh": "TP.HCM", "Đà Nẵng": "Đà Nẵng"}
MAU_TP = dict(zip(TP, [XANH, CAM, LA]))
NHIET = LinearSegmentedColormap.from_list("xanh", ["#f3f7fc", "#a9cbf3", "#257de0", "#0d3f7d"])
HAI_CHIEU = LinearSegmentedColormap.from_list("hai", ["#c8501a", "#f6c3a5", "#f4f4f4", "#a9cbf3", "#1558a8"])


def o_nhiet(a, m, chu, cmap, vmin, vmax, dam, co=10):
    a.imshow(m, cmap=cmap, vmin=vmin, vmax=vmax, aspect="auto")
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            if np.isfinite(m[i, j]):
                a.text(j, i, chu(m[i, j]), ha="center", va="center", fontsize=co, color="white" if dam(m[i, j]) else "#191919")
    a.set_xticks(np.arange(m.shape[1] + 1) - 0.5, minor=True)
    a.set_yticks(np.arange(m.shape[0] + 1) - 0.5, minor=True)
    a.grid(which="minor", color="white", lw=2)
    a.tick_params(which="both", length=0)
    a.spines[:].set_visible(False)


def ty_le_ghi():
    cot = {"district_name": "Quận", "ward_name": "Phường", "street_name": "Tên đường", "project_name": "Tên dự án",
           "bedroom_count": "Số phòng ngủ", "bathroom_count": "Số phòng vệ sinh", "floor_count": "Số tầng",
           "frontage_width": "Mặt tiền", "road_width": "Độ rộng đường", "house_direction": "Hướng nhà",
           "balcony_direction": "Hướng ban công", "house_depth": "Chiều sâu"}
    h, o = plt.subplots(1, 3, figsize=(10, 5.2), sharey=True)
    for a, t in zip(o, LOAI):
        d = pd.read_parquet(os.path.join(DU_LIEU, f"{t}_sach.parquet"), columns=["province_name", *cot])
        co = d[list(cot)].notna() & (d[list(cot)] != "")
        m = co.groupby(d["province_name"]).mean().loc[list(TP)] * 100
        print(t, (co.mean() * 100).round(1).to_dict(), m.round(0).to_dict("index"), sep="\n")
        o_nhiet(a, m.T.to_numpy(), lambda v: f"{v:.0f}", NHIET, 0, 100, lambda v: v > 55)
        a.set_xticks(range(3), TP.values())
        ten_o(a, t)
    o[0].set_yticks(range(len(cot)), cot.values())
    h.tight_layout()
    luu(h, "18_ty_le_ghi")


def tuong_quan():
    cot = {"price": "Giá cả căn", "gia_m2": "Giá mỗi m²", "area": "Diện tích", "bedroom_count": "Phòng ngủ",
           "bathroom_count": "Phòng vệ sinh", "floor_count": "Số tầng", "frontage_width": "Mặt tiền", "ngay": "Ngày đăng"}
    dung = {"chung_cu": ["price", "gia_m2", "area", "bedroom_count", "bathroom_count", "ngay"], "nha": list(cot),
            "dat": ["price", "gia_m2", "area", "frontage_width", "ngay"]}
    h, o = plt.subplots(1, 3, figsize=(10.6, 4.7), gridspec_kw={"width_ratios": [6, 8, 5]})
    for a, t in zip(o, LOAI):
        d = pd.read_parquet(os.path.join(DU_LIEU, f"{t}_chia.parquet"), columns=[c for c in dung[t] if c != "ngay"] + ["published_at", "tap"])
        d = d[d["tap"] == "train"]
        d["ngay"] = (pd.to_datetime(d["published_at"], format="ISO8601") - pd.Timestamp("2025-06-01")).dt.days
        m = d[dung[t]].corr("spearman")
        print(t, m.iloc[:2].round(2).to_string(), sep="\n")
        m = m.to_numpy(copy=True)
        m[np.triu_indices(len(m), 1)] = np.nan
        o_nhiet(a, m, lambda v: so(v, 2).replace("-", "−"), HAI_CHIEU, -1, 1, lambda v: abs(v) > 0.7, 9)
        ten = [cot[c] for c in dung[t]]
        a.set_xticks(range(len(ten)), ten, rotation=40, ha="right", rotation_mode="anchor")
        a.set_yticks(range(len(ten)), ten)
        ten_o(a, t)
    h.tight_layout()
    luu(h, "19_tuong_quan")


def hop_quan():
    d = pd.read_parquet(os.path.join(DU_LIEU, "nha_chia.parquet"), columns=["province_name", "district_name", "gia_m2", "tap"])
    d = d[(d["tap"] == "train") & d["district_name"].notna() & (d["district_name"] != "")]
    h, o = plt.subplots(1, 3, figsize=(9.8, 4.6), sharex=True)
    for a, (p, ten) in zip(o, TP.items()):
        x = d[d["province_name"] == p]
        nhieu = x["district_name"].value_counts().head(10 if p != "Đà Nẵng" else 7).index
        thu_tu = x[x["district_name"].isin(nhieu)].groupby("district_name")["gia_m2"].median().sort_values()
        print(ten, thu_tu.round(0).to_dict())
        a.boxplot([x.loc[x["district_name"] == q, "gia_m2"] for q in thu_tu.index], orientation="horizontal", whis=(5, 95), showfliers=False,
                  widths=0.62, patch_artist=True, boxprops={"facecolor": MAU_TP[p], "edgecolor": "none", "alpha": 0.75},
                  medianprops={"color": "#191919", "lw": 1.8}, whiskerprops={"color": "#8c8c8c"}, capprops={"color": "#8c8c8c"})
        a.set_yticks(range(1, len(thu_tu) + 1), ["Quận " + q if q.isdigit() else q for q in thu_tu.index])
        a.set_xscale("log")
        a.set_xticks([30, 100, 300, 1000], ["30", "100", "300", "1.000"])
        a.minorticks_off()
        a.set_title(ten, loc="left", fontweight="bold", fontsize=12)
        a.set_xlabel("Giá mỗi m² (triệu đồng)")
        don(a, "x")
    h.tight_layout()
    luu(h, "20_gia_theo_quan")


def du_doan(t):
    return pd.read_parquet(os.path.join(KET_QUA, f"du_doan_cuoi_{t}.parquet"))


def phan_bo_sai_so():
    h, o = plt.subplots(1, 3, figsize=(11, 3.7), sharey=True)
    for a, t in zip(o, LOAI):
        d = du_doan(t)
        for c, ten, mau in [("baseline", "Baseline", XAM), ("tuyen_tinh", "Tuyến tính", CAM), ("catboost", "CatBoost", XANH)]:
            e = (d[c] / d["price"] - 1) * 100
            n, v = np.histogram(e, np.arange(-80, 101, 4))
            y = n / len(e) * 100
            a.plot((v[:-1] + v[1:]) / 2, y, color=mau, lw=2, label=ten)
            if c == "catboost":
                a.fill_between((v[:-1] + v[1:]) / 2, y, color=mau, alpha=0.18, lw=0)
            print(t, c, "trung vị lệch", round(e.median(), 1), "ngoài khung %", round(((e < -80) | (e > 100)).mean() * 100, 2), "trong ±10%", round((e.abs() <= 10).mean() * 100, 1))
        a.axvline(0, color="#191919", lw=1, ls="--")
        a.set_xlim(-80, 100)
        a.set_ylim(0)
        a.set_xlabel("Sai lệch so với giá rao (%)")
        ten_o(a, t)
        don(a)
    o[0].set_ylabel("% số tin test")
    o[2].legend(frameon=False, loc="upper right")
    h.tight_layout()
    luu(h, "21_phan_bo_sai_so")


def cac_buoc():
    """Từ cách nhẩm giá đến mô hình cuối, trên cùng tập test."""
    dau = pd.read_parquet(os.path.join(KET_QUA, "du_doan_test.parquet"))
    h, o = plt.subplots(1, 3, figsize=(11, 3.1))
    ten = ["Baseline", "Tuyến tính", "CatBoost bản đầu", "CatBoost bản cuối"]
    for a, t in zip(o, LOAI):
        d, b = du_doan(t), dau[dau["loai"] == t]
        lech = [(d[c] / d["price"] - 1).abs() * 100 for c in ["baseline", "tuyen_tinh"]] + [(b["CatBoost"] / b["that"] - 1).abs() * 100, (d["catboost"] / d["price"] - 1).abs() * 100]
        x, g = [e.mean() for e in lech], [e.median() for e in lech]
        print(t, np.round(x, 2), np.round(g, 2))
        y = np.arange(4)[::-1]
        a.hlines(y, g, x, color="#d5d9de", lw=5, zorder=1)
        a.scatter(g, y, s=75, color=LA, zorder=2, label="MdAPE")
        a.scatter(x, y, s=75, color=XANH, zorder=2, label="MAPE")
        rong = max(x) * 1.2
        for i in range(4):
            a.annotate(so(x[i]), (x[i], y[i]), xytext=(8, 0), textcoords="offset points", va="center", fontsize=10)
            a.annotate(so(g[i]), (g[i], y[i]), xytext=(-8, 0), textcoords="offset points", va="center", ha="right", fontsize=10)
        a.set_xlim(0, rong)
        a.set_ylim(-0.6, 3.6)
        a.set_yticks(y, ten if a is o[0] else [""] * 4)
        a.set_xlabel("Sai số trên tập test (%)")
        ten_o(a, t)
        don(a, "x")
    h.legend(*o[0].get_legend_handles_labels(), frameon=False, loc="upper right", ncols=2, bbox_to_anchor=(0.995, 1.03))
    h.tight_layout()
    luu(h, "22_cac_buoc")


def theo_o_trong():
    h, o = plt.subplots(1, 3, figsize=(11, 3.4))
    for a, t in zip(o, LOAI):
        d = du_doan(t)
        d["e"] = (d["catboost"] / d["price"] - 1).abs() * 100
        g = d.groupby("o_trong")["e"].agg(["mean", "size"])
        g = g[g["size"] >= 200]
        print(t, g.round(1).to_dict("index"))
        c = a.bar(g.index.astype(str), g["mean"], width=0.68, color=MAU_LOAI[t])
        a.bar_label(c, [so(v) for v in g["mean"]], padding=3, fontsize=10, color="#191919")
        a.set_ylim(0, g["mean"].max() * 1.14)
        a.yaxis.set_major_locator(plt.MaxNLocator(5, integer=True))
        a.set_xlabel("Số đặc trưng bị thiếu")
        ten_o(a, t)
        don(a)
    o[0].set_ylabel("MAPE trên tập test (%)")
    h.tight_layout()
    luu(h, "23_loi_theo_o_trong")


if __name__ == "__main__":
    for ham in [ty_le_ghi, tuong_quan, hop_quan, phan_bo_sai_so, cac_buoc, theo_o_trong]:
        ham()
