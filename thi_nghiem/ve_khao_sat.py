"""Hình 08: trung vị giá rao mỗi m² theo tháng đăng tin (tập train)."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from chung import GOC, KET_QUA, LOAI

plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "axes.edgecolor": "#bbbbbb", "text.color": "#191919", "axes.labelcolor": "#666666",
                     "xtick.color": "#666666", "ytick.color": "#666666"})
MAU = {"Hà Nội": "#257de0", "Hồ Chí Minh": "#f47230", "Đà Nẵng": "#00b894"}
TEN = {"chung_cu": "Chung cư", "nha": "Nhà", "dat": "Đất"}
d = pd.read_csv(os.path.join(KET_QUA, "khao_sat_thang.csv"))
hinh, o = plt.subplots(1, 3, figsize=(11, 3.9))
for a, t in zip(o, LOAI):
    for tp, mau in MAU.items():
        x = d[(d["loai"] == t) & (d["province_name"] == tp)].sort_values("thang")
        a.plot(range(len(x)), x["median"], color=mau, lw=2, marker="o", ms=4.5, mec="white", mew=0.8, label=tp.replace("Hồ Chí Minh", "TP.HCM"))
        a.set_xticks(range(0, len(x), 3), [f"{int(s[5:])}/{s[:4]}" for s in x["thang"]][::3])
    a.set_title(TEN[t], loc="left", fontweight="bold", fontsize=12)
    a.set_ylim(0, None)
    a.grid(axis="y", color="#e9e9e9", lw=0.8)
    a.set_axisbelow(True)
    a.spines[["top", "right", "left"]].set_visible(False)
    a.tick_params(length=0)
o[0].set_ylabel("Triệu đồng mỗi m²")
hinh.legend(*o[0].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.06))
hinh.tight_layout()
hinh.savefig(os.path.join(GOC, "hinh", "08_gia_theo_thang.png"), dpi=200, bbox_inches="tight")
