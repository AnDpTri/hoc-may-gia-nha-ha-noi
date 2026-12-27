"""Hình 09: phân bố diện tích. Hình 10: giá theo diện tích và theo số tầng (đều trên tập train)."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from chung import DU_LIEU, GOC, LOAI

plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "axes.edgecolor": "#bbbbbb", "text.color": "#191919", "axes.labelcolor": "#666666",
                     "xtick.color": "#666666", "ytick.color": "#666666"})
XANH = "#257de0"
TEN = {"chung_cu": "Chung cư", "nha": "Nhà", "dat": "Đất"}


def don(a, truc="y"):
    a.grid(axis=truc, color="#e9e9e9", lw=0.8)
    a.set_axisbelow(True)
    a.spines[["top", "right", "left"]].set_visible(False)
    a.tick_params(length=0)


bang = {}
for t in LOAI:
    d = pd.read_parquet(os.path.join(DU_LIEU, f"{t}_chia.parquet"), columns=["area", "gia_ty", "gia_m2", "floor_count", "tap"])
    bang[t] = d[d["tap"] == "train"]

h, o = plt.subplots(1, 3, figsize=(11, 3.4))
for a, t in zip(o, LOAI):
    x = bang[t]["area"].clip(10, 1000)
    a.hist(x, bins=np.geomspace(10, 1000, 45), color=XANH, edgecolor="white", linewidth=0.5, weights=np.full(len(x), 100 / len(x)))
    m = bang[t]["area"].median()
    a.axvline(m, color="#191919", lw=1.2, ls="--")
    a.annotate(f"Trung vị {m:.0f} m²", (m, 0.95), xycoords=("data", "axes fraction"), xytext=(8, 0), textcoords="offset points", fontsize=10)
    a.set_xscale("log")
    a.set_xticks([10, 30, 100, 300, 1000], ["10", "30", "100", "300", "1.000"])
    a.minorticks_off()
    a.set_title(TEN[t], loc="left", fontweight="bold", fontsize=12)
    a.set_xlabel("Diện tích (m², thang logarit)")
    don(a)
o[0].set_ylabel("% số tin")
h.tight_layout()
h.savefig(os.path.join(GOC, "hinh", "09_phan_bo_dien_tich.png"), dpi=200)

h, o = plt.subplots(1, 2, figsize=(11, 3.9), gridspec_kw={"width_ratios": [1.15, 1]})
for t, mau in zip(LOAI, [XANH, "#f47230", "#00b894"]):
    d = bang[t]
    n = pd.cut(d["area"], np.geomspace(20, 500, 13))
    g = d.groupby(n, observed=True)["gia_ty"].agg(["median", "size"])
    g = g[g["size"] >= 100]
    o[0].plot([i.mid for i in g.index], g["median"], color=mau, lw=2, marker="o", ms=5, mec="white", mew=0.8, label=TEN[t])
o[0].set_xscale("log")
o[0].set_yscale("log")
o[0].set_xticks([20, 50, 100, 200, 500], ["20", "50", "100", "200", "500"])
o[0].set_yticks([1, 3, 10, 30, 100], ["1", "3", "10", "30", "100"])
o[0].minorticks_off()
o[0].set_xlabel("Diện tích (m², thang logarit)")
o[0].set_ylabel("Trung vị giá cả căn (tỷ đồng, thang logarit)")
o[0].set_title("Giá theo diện tích", loc="left", fontweight="bold", fontsize=12)
o[0].legend(frameon=False)
don(o[0], "both")
d = bang["nha"]
g = d[d["floor_count"].between(1, 8)].groupby("floor_count")["gia_m2"].median()
c = o[1].bar(g.index.astype(int).astype(str), g, color=XANH, width=0.68)
o[1].bar_label(c, [f"{v:.0f}" for v in g], padding=3, fontsize=10, color="#191919")
o[1].set_xlabel("Số tầng")
o[1].set_ylabel("Trung vị giá mỗi m² (triệu đồng)")
o[1].set_title("Nhà: giá mỗi m² theo số tầng", loc="left", fontweight="bold", fontsize=12)
don(o[1])
h.tight_layout()
h.savefig(os.path.join(GOC, "hinh", "10_gia_theo_dac_trung.png"), dpi=200)
