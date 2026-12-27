"""Vẽ các hình kết quả 11 đến 17 từ các bảng trong ket_qua/.

    python thi_nghiem/ve_ket_qua.py [thư mục kết quả] [thư mục hình]
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, LogNorm

from chung import GOC, KET_QUA, LOAI

KQ = sys.argv[1] if len(sys.argv) > 1 else KET_QUA
HINH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(GOC, "hinh")
sys.stdout.reconfigure(encoding="utf-8")
XANH, CAM, LA, XAM = "#257de0", "#f47230", "#00b894", "#9aa3ad"
TEN = {"chung_cu": "Chung cư", "nha": "Nhà", "dat": "Đất"}
MAU_LOAI = dict(zip(LOAI, [XANH, CAM, LA]))
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "axes.edgecolor": "#bbbbbb", "text.color": "#191919", "axes.labelcolor": "#666666",
                     "xtick.color": "#666666", "ytick.color": "#666666"})


def so(v, n=1):
    return f"{v:.{n}f}".replace(".", ",")


def don(a, truc="y"):
    a.grid(axis=truc, color="#e9e9e9", lw=0.8)
    a.set_axisbelow(True)
    a.spines[["top", "right", "left"]].set_visible(False)
    a.tick_params(length=0)


def ten_o(a, t):
    a.set_title(TEN[t], loc="left", fontweight="bold", fontsize=12)


def doc(f):
    f = os.path.join(KQ, f)
    return pd.read_csv(f) if os.path.exists(f) else None


def luu(h, ten):
    h.savefig(os.path.join(HINH, ten + ".png"), dpi=200, bbox_inches="tight")
    plt.close(h)
    print("đã vẽ", ten)


def h11(d):
    h, o = plt.subplots(1, 3, figsize=(11, 3.6))
    for a, t in zip(o, LOAI):
        g = d[d["loai"] == t].groupby("model")["MAPE"].agg(["mean", "std"]).reindex(["Baseline", "Hồi quy tuyến tính", "CatBoost"])
        a.bar(["Baseline", "Tuyến tính", "CatBoost"], g["mean"], yerr=g["std"], color=[XAM, CAM, XANH], width=0.66,
              error_kw={"ecolor": "#191919", "elinewidth": 1.2, "capsize": 4})
        for i, (m, s) in enumerate(g.to_numpy()):
            a.annotate(so(m), (i, m + s), ha="center", xytext=(0, 5), textcoords="offset points", fontweight="bold")
        a.set_ylim(0, g["mean"].max() * 1.16)
        ten_o(a, t)
        don(a)
    o[0].set_ylabel("MAPE trung bình 5 vòng (%)")
    h.tight_layout()
    luu(h, "11_so_sanh_5fold")


def h12(d):
    h, o = plt.subplots(1, 3, figsize=(12, 4.2))
    for a, t in zip(o, LOAI):
        x = d[d["loai"] == t].set_index("cau_hinh")["MAPE"]
        x = (x.drop("Đủ đặc trưng") - x["Đủ đặc trưng"]).sort_values()
        a.barh([k.replace("Thêm tất cả cột để dành", "Thêm mọi đặc trưng bổ sung") for k in x.index], x, color=[LA if v < 0 else XANH for v in x], height=0.64)
        rong = x.max() - min(x.min(), 0)
        for i, v in enumerate(x):
            a.annotate(("+" if v > 0 else "−" if v < 0 else "") + so(abs(v), 2), (max(v, 0), i), va="center", xytext=(5, 0), textcoords="offset points", fontsize=10)
        a.axvline(0, color="#191919", lw=1)
        a.set_xlim(min(x.min(), 0) - rong * 0.04, x.max() + rong * 0.24)
        ten_o(a, t)
        a.set_xlabel("Thay đổi MAPE (điểm %)")
        don(a, "x")
        a.tick_params(axis="y", labelcolor="#191919")
    h.tight_layout()
    luu(h, "12_ablation")


def h13(d):
    h, o = plt.subplots(1, 3, figsize=(11, 3.6))
    for a, t in zip(o, LOAI):
        x = d[d["loai"] == t].sort_values("so_tin")
        for c, m, n in (("MAPE_train", XANH, "Train"), ("MAPE_valid", CAM, "Valid")):
            a.plot(x["so_tin"] / 1000, x[c], color=m, lw=2, marker="o", ms=5.5, mec="white", mew=0.8, label=n)
        a.set_xscale("log")
        a.set_xticks(x["so_tin"] / 1000, [f"{v / 1000:,.0f}".replace(",", ".") for v in x["so_tin"]])
        a.minorticks_off()
        a.set_ylim(0, x["MAPE_valid"].max() * 1.12)
        a.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5, integer=True))
        a.set_xlabel("Số tin huấn luyện (nghìn, thang logarit)")
        ten_o(a, t)
        don(a)
    o[0].set_ylabel("MAPE (%)")
    o[0].legend(frameon=False, loc="lower right")
    h.tight_layout()
    luu(h, "13_duong_cong_hoc")


def h14(d):
    h, o = plt.subplots(1, 3, figsize=(11, 3.6))
    for a, t in zip(o, LOAI):
        x = d[(d["loai"] == t) & (d["cay"] >= 20)]
        for c, m, n in (("train", XANH, "Train"), ("valid", CAM, "Valid")):
            a.plot(x["cay"], x[c], color=m, lw=2, label=n)
        a.set_ylim(x["train"].min() * 0.92, x.loc[x["cay"] >= 100, "valid"].max() * 1.12)
        a.set_xlabel("Số cây")
        a.xaxis.set_major_formatter(lambda v, _: f"{v:,.0f}".replace(",", "."))
        a.yaxis.set_major_formatter(lambda v, _: so(v, 2))
        ten_o(a, t)
        don(a)
    o[0].set_ylabel("RMSE trên logarit của giá")
    o[0].legend(frameon=False)
    h.tight_layout()
    luu(h, "14_sai_so_theo_so_cay")


def h15(du_doan):
    mau = LinearSegmentedColormap.from_list("xanh", ["#dcebfb", "#257de0", "#0b2f5c"])
    h, o = plt.subplots(1, 3, figsize=(11.5, 3.9), layout="constrained")
    for a, t in zip(o, LOAI):
        d = du_doan[t]
        x, y = d["price"] / 1e9, d["catboost"] / 1e9
        lo, hi = {"chung_cu": (0.8, 100), "nha": (0.8, 300), "dat": (0.3, 300)}[t]
        c = a.hexbin(x, y, gridsize=55, xscale="log", yscale="log", extent=(np.log10(lo), np.log10(hi)) * 2, cmap=mau, norm=LogNorm(), mincnt=1, linewidths=0)
        a.plot([lo, hi], [lo, hi], color="#191919", lw=1.2, ls="--")
        a.set_xlim(lo, hi)
        a.set_ylim(lo, hi)
        n = [v for v in (1, 3, 10, 30, 100, 300) if lo <= v <= hi]
        a.set_xticks(n, n)
        a.set_yticks(n, n)
        a.minorticks_off()
        a.set_aspect("equal")
        a.set_xlabel("Giá rao (tỷ đồng)")
        ten_o(a, t)
        don(a, "both")
        h.colorbar(c, ax=a, shrink=0.8, format=lambda v, _: f"{v:,.0f}".replace(",", "."), label="Số tin" if t == "dat" else None).outline.set_visible(False)
    o[0].set_ylabel("Giá dự đoán (tỷ đồng)")
    luu(h, "15_du_doan_va_gia_rao")


def h16(du_doan):
    h, o = plt.subplots(1, 2, figsize=(11, 3.9))
    for t in LOAI:
        d = du_doan[t]
        nhom = pd.qcut(d["price"].rank(method="first"), 10, labels=range(1, 11))
        o[0].plot(range(1, 11), ((d["catboost"] - d["price"]).abs() / d["price"] * 100).groupby(nhom, observed=True).mean(), color=MAU_LOAI[t], lw=2, marker="o", ms=5.5, mec="white", mew=0.8, label=TEN[t])
        o[1].plot(range(1, 11), ((d["catboost"] / d["price"] - 1) * 100).groupby(nhom, observed=True).median(), color=MAU_LOAI[t], lw=2, marker="o", ms=5.5, mec="white", mew=0.8, label=TEN[t])
    o[0].set_ylim(0, None)
    o[0].set_ylabel("MAPE (%)")
    o[0].set_title("Sai số theo mức giá", loc="left", fontweight="bold", fontsize=12)
    o[1].axhline(0, color="#191919", lw=1)
    o[1].set_ylabel("Trung vị độ lệch (%)")
    o[1].set_title("Dự đoán cao hơn (+) hoặc thấp hơn (−) giá rao", loc="left", fontweight="bold", fontsize=12)
    for a in o:
        a.set_xticks(range(1, 11))
        a.set_xlabel("Nhóm giá, từ 10% rẻ nhất (1) đến 10% đắt nhất (10)")
        don(a)
    o[0].legend(frameon=False)
    h.tight_layout()
    luu(h, "16_loi_theo_muc_gia")


def h17(d):
    nhan = {"area": "Diện tích", "ngay": "Ngày đăng", "bedroom_count": "Số phòng ngủ", "bathroom_count": "Số phòng vệ sinh", "floor_count": "Số tầng", "frontage_width": "Mặt tiền",
            "road_width": "Đường trước nhà", "thanh_pho": "Thành phố", "quan": "Quận", "phuong": "Phường", "du_an": "Dự án", "duong": "Tên đường", "huong_nha": "Hướng nhà", "huong_ban_cong": "Hướng ban công"}
    h, o = plt.subplots(1, 3, figsize=(11.5, 4))
    for a, t in zip(o, LOAI):
        x = d[d["loai"] == t].sort_values("phan_tram")
        c = a.barh(x["dac_trung"].map(nhan), x["phan_tram"], color=XANH, height=0.66)
        a.bar_label(c, [so(v) for v in x["phan_tram"]], padding=4, fontsize=10, color="#191919")
        a.set_xlim(0, x["phan_tram"].max() * 1.18)
        a.set_xlabel("Mức ảnh hưởng (%)")
        ten_o(a, t)
        don(a, "x")
        a.tick_params(axis="y", labelcolor="#191919")
    h.tight_layout()
    luu(h, "17_muc_anh_huong")


if __name__ == "__main__":
    for ham, f in ((h11, "kfold.csv"), (h12, "dac_trung.csv"), (h13, "hoc_dan.csv"), (h14, "lich_su_cuoi.csv"), (h17, "do_quan_trong_cuoi.csv")):
        d = doc(f)
        if d is not None and set(d["loai"]) == set(LOAI):
            ham(d)
        else:
            print("chưa đủ số liệu:", f)
    f = {t: os.path.join(KQ, f"du_doan_cuoi_{t}.parquet") for t in LOAI}
    if all(map(os.path.exists, f.values())):
        dd = {t: pd.read_parquet(p) for t, p in f.items()}
        h15(dd)
        h16(dd)
