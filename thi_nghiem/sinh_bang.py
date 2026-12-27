"""Sinh các bảng của phụ lục D trong báo cáo từ các file trong ket_qua/.

    python thi_nghiem/sinh_bang.py
"""
import os

import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KQ = os.path.join(GOC, "ket_qua")
TEN = {"chung_cu": "Chung cư", "nha": "Nhà", "dat": "Đất"}


def so(v, n=2):
    return f"{v:,.{n}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def doc(ten):
    return pd.read_csv(os.path.join(KQ, ten + ".csv"))


def bang(tieu_de, nhan, cot, dau, hang, ghi_chu=""):
    """hang: danh sách (các ô, có kẻ ngang hết bảng hay không)."""
    r = ["\\begin{table}[!ht]", "\\centering\\small", f"\\caption{{{tieu_de}}}\\label{{tab:{nhan}}}", f"\\begin{{tabular}}{{{cot}}}", "\\hline",
         " & ".join(f"\\textbf{{{c}}}" for c in dau) + "\\\\ \\hline"]
    for o, het in hang:
        r.append(" & ".join(o) + "\\\\ " + ("\\hline" if het else f"\\cline{{2-{len(dau)}}}"))
    r.append("\\end{tabular}")
    if ghi_chu:
        r.append("\n\\vspace{3pt}{\\small " + ghi_chu + "}")
    return "\n".join(r + ["\\end{table}", ""])


def theo_loai(d, dong):
    """Gộp ô tên loại: chỉ ghi ở dòng đầu của mỗi loại."""
    ra = []
    for t, ten in TEN.items():
        x = [dong(r) for r in d[d["loai"] == t].itertuples()]
        ra += [([ten if i == 0 else "", *o], i == len(x) - 1) for i, o in enumerate(x)]
    return ra


def kfold(cot, nhan):
    d = doc("kfold").pivot_table(index=["loai", "model"], columns="vong", values=cot, sort=False).reset_index()
    return bang(f"{cot} của từng vòng 5-fold (\\%)", nhan, "|l|l|" + "r|" * 5, ["Loại", "Mô hình"] + [f"Vòng {i}" for i in range(1, 6)],
                theo_loai(d, lambda r: [r[2], *(so(v) for v in r[3:])]))


def thoi_gian():
    d = doc("kfold").dropna(subset=["giay"])
    g = d.groupby("loai")["giay"].agg(["mean", "min", "max"])
    h = [([TEN[t], so(g.loc[t, "mean"], 0), f"{g.loc[t, 'min']:.0f}--{g.loc[t, 'max']:.0f}"], True) for t in TEN]
    return bang("Thời gian chạy một vòng 5-fold (giây)", "dthoigian", "|l|r|c|", ["Loại", "Trung bình", "Ngắn nhất -- dài nhất"], h,
                "Gồm baseline, hồi quy tuyến tính và CatBoost 2.000 cây trên GPU.")


def dac_trung():
    d = doc("dac_trung")
    goc = d[d["cau_hinh"] == "Đủ đặc trưng"].set_index("loai")["MAPE"]
    d["lech"] = d["MAPE"] - d["loai"].map(goc)
    d["cau_hinh"] = d["cau_hinh"].replace({"Đủ đặc trưng": "Bộ đặc trưng bản đầu", "Thêm tất cả cột để dành": "Thêm mọi đặc trưng bổ sung"})
    dau = lambda v: "0" if abs(v) < 1e-9 else ("+" if v > 0 else "$-$") + so(abs(v))
    return bang("Kết quả thêm và bớt đặc trưng trên tập valid (\\%)", "ddactrung", "|l|l|r|r|r|r|", ["Loại", "Bộ đặc trưng", "Số cột", "MAPE", "Thay đổi", "MdAPE"],
                theo_loai(d, lambda r: [r.cau_hinh, str(r.so_cot), so(r.MAPE), dau(r.lech), so(r.MdAPE)]))


def tham_so():
    d = doc("tham_so")
    k = ["depth", "learning_rate", "l2_leaf_reg"]
    p = d.pivot_table(index=["loai", *k], columns="vong", values="MAPE", sort=False).reset_index()
    p["tb"] = p[[1, 2, 3]].mean(axis=1)
    p.columns = ["loai", *k, "v1", "v2", "v3", "tb"]
    tot = p.groupby("loai")["tb"].transform("min")
    p["tot"] = p["tb"] == tot
    return bang("MAPE từng vòng 3-fold của 8 cấu hình CatBoost (\\%)", "dthamso", "|l|c|c|c|r|r|r|r|",
                ["Loại", "Độ sâu", "Tốc độ học", "Phạt L2", "Vòng 1", "Vòng 2", "Vòng 3", "Trung bình"],
                theo_loai(p, lambda r: [f"{r.depth:.0f}", f"{r.learning_rate:g}".replace(".", ","), f"{r.l2_leaf_reg:.0f}", so(r.v1), so(r.v2), so(r.v3),
                                        f"\\textbf{{{so(r.tb)}}}" if r.tot else so(r.tb)]), "Chữ đậm là cấu hình có MAPE trung bình thấp nhất của mỗi loại.")


def hoc_dan():
    return bang("Số liệu của đường cong học (\\%)", "dhocdan", "|l|r|r|r|r|r|r|",
                ["Loại", "Tỷ lệ", "Số tin", "MAPE train", "MAPE valid", "MdAPE train", "MdAPE valid"],
                theo_loai(doc("hoc_dan"), lambda r: [f"{r.phan_tram}\\%", so(r.so_tin, 0), so(r.MAPE_train), so(r.MAPE_valid), so(r.MdAPE_train), so(r.MdAPE_valid)]))


def moc_gia():
    return bang("Các mốc lọc giá đã thử và kết quả trên tập valid", "dmocgia", "|l|c|r|r|r|r|r|",
                ["Loại", "Số bước", "Mốc dưới", "Mốc trên", "Tin train", "MAPE (\\%)", "MdAPE (\\%)"],
                theo_loai(doc("moc_gia"), lambda r: [str(r.so_buoc), so(r.moc_duoi, 1), so(r.moc_tren, 0), so(r.so_train, 0), so(r.MAPE), so(r.MdAPE)]),
                "Mốc tính bằng triệu đồng mỗi m².")


def diem_cuoi():
    d = doc("diem_cuoi")
    d = d[d["model"] == "CatBoost"]
    d["tap"] = d["tap"].replace({"train": "train (mẫu)", "test, căn chưa gặp": "test, mẫu chưa gặp"})
    return bang("Bốn chỉ số của mô hình cuối trên từng tập", "ddiemcuoi", "|l|l|r|r|r|r|r|",
                ["Loại", "Tập", "Số tin", "MAPE (\\%)", "MdAPE (\\%)", "MAE (tỷ)", "RMSE (tỷ)"],
                theo_loai(d, lambda r: [r.tap, so(r.so_tin, 0), so(r.MAPE), so(r.MdAPE), so(r.MAE_ty), so(r.RMSE_ty)]))


muc = [("Kết quả từng vòng kiểm định chéo", "Bảng \\ref{tab:dkfold} và \\ref{tab:dkfoldmd} là MAPE và MdAPE của từng vòng, bổ sung cho Bảng \\ref{tab:kfold}. Ở cả hai chỉ số, CatBoost thấp nhất trong mọi vòng. Bảng \\ref{tab:dthoigian} ghi thời gian chạy.",
        [kfold("MAPE", "dkfold"), kfold("MdAPE", "dkfoldmd"), thoi_gian()]),
       ("Thêm và bớt đặc trưng", "Bảng \\ref{tab:ddactrung} là số liệu đầy đủ của Hình \\ref{fig:ablation}. Mọi mô hình ở đây dùng 1.000 cây.", [dac_trung()]),
       ("Tối ưu siêu tham số", "Bảng \\ref{tab:dthamso} tách Bảng \\ref{tab:thamso} theo từng vòng.", [tham_so()]),
       ("Đường cong học và mốc lọc giá", "Bảng \\ref{tab:dhocdan} là số liệu của Hình \\ref{fig:hocdan}. Bảng \\ref{tab:dmocgia} ghi các mốc giá ứng với độ rộng 2, 3 và 4 bước.", [hoc_dan(), moc_gia()]),
       ("Mô hình cuối", "Bảng \\ref{tab:ddiemcuoi} gồm cả bốn chỉ số của mô hình cuối trên từng tập.", [diem_cuoi()])]
with open(os.path.join(GOC, "bao_cao", "tex", "bang_chi_tiet.tex"), "w", encoding="utf-8", newline="\n") as f:
    f.write("% Sinh tự động bằng thi_nghiem/sinh_bang.py, không sửa tay\n")
    for ten, loi, b in muc:
        f.write(f"\\section{{{ten}}}\n{loi}\n\n" + "\n".join(b) + "\n")
