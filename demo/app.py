"""Demo: nhập đặc điểm một căn, model trả về giá rao dự đoán.

    .venv\\Scripts\\python demo\\app.py      rồi mở http://127.0.0.1:7860
"""
import json
import os
import sys
from datetime import date

import gradio as gr
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(GOC, "thi_nghiem"))
from chung import KET_QUA, bang_cat, tao_dac_trung  # noqa: E402

TEN = {"Chung cư": "chung_cu", "Nhà": "nha", "Đất": "dat"}
KHONG_RO = "Không rõ"
HUONG = [KHONG_RO, "Đông", "Tây", "Nam", "Bắc", "Đông Nam", "Đông Bắc", "Tây Nam", "Tây Bắc"]
CAU_HINH = json.load(open(os.path.join(KET_QUA, "demo.json"), encoding="utf-8"))
DIA_CHI = pd.read_parquet(os.path.join(KET_QUA, "demo_dia_chi.parquet"))
TIN = pd.read_parquet(os.path.join(KET_QUA, "demo_tin.parquet"))
MODEL = {}


def model(loai):
    if loai not in MODEL:
        MODEL[loai] = CatBoostRegressor().load_model(os.path.join(KET_QUA, f"demo_{loai}.cbm"))
    return MODEL[loai]


def loc(loai, **dieu_kien):
    d = DIA_CHI[DIA_CHI["loai"] == TEN[loai]]
    for c, v in dieu_kien.items():
        if v and v != KHONG_RO:
            d = d[d[c] == v]
    return d


def ten_day_du(cot, x):
    """Dữ liệu ghi 'Quận 7' là '7', hiện ra cho dễ đọc."""
    return {"district_name": "Quận ", "ward_name": "Phường "}.get(cot, "") + x if x.isdigit() else x


def chon(d, cot):
    ds = sorted((x for x in d[cot].unique() if x), key=lambda x: (not x.isdigit(), int(x) if x.isdigit() else 0, x))
    return [(KHONG_RO, KHONG_RO)] + [(ten_day_du(cot, x), x) for x in ds]


def doi_loai(loai, tp):
    la_cc, co_phong, la_nha = loai == "Chung cư", loai != "Đất", loai == "Nhà"
    return (gr.update(choices=chon(loc(loai, province_name=tp), "district_name"), value=KHONG_RO), gr.update(visible=la_cc, value=KHONG_RO),
            gr.update(visible=co_phong), gr.update(visible=co_phong), gr.update(visible=la_nha), gr.update(visible=not la_cc), gr.update(visible=not la_cc),
            gr.update(visible=loai == "Đất", value=KHONG_RO))


def doi_quan(loai, tp, quan):
    d = loc(loai, province_name=tp, district_name=quan)
    return gr.update(choices=chon(d, "ward_name"), value=KHONG_RO), gr.update(choices=chon(d, "street_name"), value=KHONG_RO), gr.update(choices=chon(d, "project_name"), value=KHONG_RO)


def doi_du_an(loai, tp, quan, du_an, phuong):
    """Dự án chỉ nằm ở một phường thì tự chọn phường đó."""
    d = loc(loai, province_name=tp, district_name=quan, project_name=du_an)
    p = [x for x in d["ward_name"].unique() if x]
    return p[0] if du_an != KHONG_RO and quan != KHONG_RO and phuong == KHONG_RO and len(p) == 1 else gr.update()


def dia_chi_co_that(t, x):
    """Người dùng để trống phường, đường hoặc dự án nghĩa là chưa biết, khác với tin rao cố ý bỏ trống (thường rẻ hơn).
    Trả về địa chỉ của tối đa 300 tin rao thật khớp với phần đã biết (nơi nhiều tin được tính nhiều hơn) để dự đoán từng nơi rồi lấy trung vị."""
    cot = ["district_name", "ward_name", "street_name"] + (["project_name"] if t == "chung_cu" else [])
    biet, thieu = [c for c in cot if x[c]], [c for c in cot if not x[c]]
    if not thieu:
        return None
    for nguon in (TIN, DIA_CHI):
        d = nguon[(nguon["loai"] == t) & (nguon["province_name"] == x["province_name"])]
        for c in biet:
            d = d[d[c] == x[c]]
        for c in thieu:             # ưu tiên địa chỉ ghi đủ
            d = d[d[c] != ""] if (d[c] != "").any() else d
        if len(d):
            return d[["province_name", "district_name", "ward_name", "street_name", "project_name"]].sample(min(len(d), 300), random_state=1)
    return None


def doan(t, x):
    """x: các ô của một căn. Trả về giá dự đoán, hai đầu khoảng tham khảo và số địa chỉ khác nhau đã dùng."""
    c, dc = CAU_HINH[t], dia_chi_co_that(t, x)
    b = pd.DataFrame([x]) if dc is None else dc.assign(**{k: v for k, v in x.items() if k not in dc.columns})
    if t != "chung_cu":
        b["project_name"] = ""
    gia = np.exp(model(t).predict(bang_cat(tao_dac_trung(b), c["so"] + c["chu"], c["chu"])))
    return float(np.median(gia)), float(np.quantile(gia, 0.1)) * c["ti_le_10"], float(np.quantile(gia, 0.9)) * c["ti_le_90"], len(dc.drop_duplicates()) if dc is not None else 0


def tien(v):
    return f"{v / 1e9:,.2f} tỷ".replace(",", "_").replace(".", ",").replace("_", ".")


def dinh_gia(loai, tp, quan, phuong, duong, du_an, dien_tich, phong_ngu, phong_vs, so_tang, mat_tien, duong_rong, huong, ngay):
    if not dien_tich or dien_tich <= 0:
        return "Hãy nhập diện tích lớn hơn 0.", None
    try:
        ngay = pd.to_datetime(ngay or "2026-03-31", format="%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        return "Ngày đăng phải ghi theo dạng năm-tháng-ngày, ví dụ 2026-03-31.", None
    t, bo = TEN[loai], lambda x: "" if x in (None, KHONG_RO) else x
    so = lambda x: float(x) if x else np.nan
    x = {"province_name": tp, "district_name": bo(quan), "ward_name": bo(phuong), "street_name": bo(duong),
         "project_name": bo(du_an) if t == "chung_cu" else "", "house_direction": bo(huong) if t == "dat" else "", "balcony_direction": "",
         "road_width": so(duong_rong) if t != "chung_cu" else np.nan,
         "area": float(dien_tich), "bedroom_count": so(phong_ngu), "bathroom_count": so(phong_vs),
         "floor_count": so(so_tang), "frontage_width": so(mat_tien), "published_at": ngay}
    gia, thap, cao, so_noi = doan(t, x)
    giai_thich = (f"Địa chỉ chưa đủ nên đây là mức ở giữa của {so_noi} địa chỉ có thật trong khu, và khoảng này rộng hơn. Chọn thêm phường, đường hoặc dự án để dự đoán sát hơn."
                  if so_noi > 1 else f"Trên tập valid, khoảng 80% số tin {loai.lower()} có giá rao nằm trong khoảng tính theo cách này.")
    ket_qua = (f"## Giá rao dự đoán: {tien(gia)}\n\nTương đương **{gia / dien_tich / 1e6:,.0f} triệu/m²**.\n\n"
               f"Khoảng tham khảo: **{tien(thap)} – {tien(cao)}**. {giai_thich}\n\n"
               "*Đây là giá người bán thường rao, không phải giá giao dịch.*")
    gan = TIN[(TIN["loai"] == t) & (TIN["province_name"] == tp)]
    for cot, v in [("district_name", bo(quan)), ("ward_name", bo(phuong)), ("project_name", bo(du_an))]:
        if v and (gan[cot] == v).sum() >= 5:
            gan = gan[gan[cot] == v]
    gan = gan.assign(lech=(gan["area"] - dien_tich).abs()).nsmallest(5, "lech")
    bang = pd.DataFrame({"Quận": gan["district_name"].map(lambda v: ten_day_du("district_name", v)), "Phường": gan["ward_name"].map(lambda v: ten_day_du("ward_name", v)), "Dự án": gan["project_name"], "Diện tích (m²)": gan["area"].round(1),
                         "Giá rao (tỷ)": (gan["price"] / 1e9).round(2), "Triệu/m²": (gan["price"] / gan["area"] / 1e6).round(0)}).replace("", "–")
    return ket_qua, bang


with gr.Blocks(title="Dự đoán giá rao bất động sản") as app:
    gr.Markdown("# Dự đoán giá rao bất động sản\nChung cư, nhà và đất ở Hà Nội, TP.HCM, Đà Nẵng. Ô nào không biết thì để *Không rõ*, ô số thì để 0.")
    with gr.Row():
        with gr.Column():
            loai = gr.Radio(list(TEN), value="Chung cư", label="Loại")
            tp = gr.Radio([("Hà Nội", "Hà Nội"), ("TP.HCM", "Hồ Chí Minh"), ("Đà Nẵng", "Đà Nẵng")], value="Hà Nội", label="Thành phố")
            quan = gr.Dropdown(chon(loc("Chung cư", province_name="Hà Nội"), "district_name"), value=KHONG_RO, label="Quận, huyện")
            phuong = gr.Dropdown([KHONG_RO], value=KHONG_RO, label="Phường, xã")
            duong = gr.Dropdown([KHONG_RO], value=KHONG_RO, label="Đường")
            du_an = gr.Dropdown([KHONG_RO], value=KHONG_RO, label="Dự án")
        with gr.Column():
            dien_tich = gr.Number(70, label="Diện tích (m²)", minimum=0)
            phong_ngu = gr.Number(2, label="Số phòng ngủ", minimum=0, precision=0)
            phong_vs = gr.Number(2, label="Số phòng vệ sinh", minimum=0, precision=0)
            so_tang = gr.Number(None, label="Số tầng", minimum=0, precision=0, visible=False)
            mat_tien = gr.Number(None, label="Mặt tiền (m)", minimum=0, visible=False)
            duong_rong = gr.Number(None, label="Đường trước nhà rộng (m)", minimum=0, visible=False)
            huong = gr.Dropdown(HUONG, value=KHONG_RO, label="Hướng", visible=False)
            ngay = gr.Textbox("2026-03-31", label="Ngày đăng (năm-tháng-ngày)", info="Dữ liệu học từ 1/6/2025 đến 30/3/2026")
            nut = gr.Button("Dự đoán", variant="primary")
    ket_qua = gr.Markdown()
    bang = gr.Dataframe(label="Tin tương tự trong tập train, diện tích gần nhất", interactive=False)
    for o in (loai, tp):
        o.change(doi_loai, [loai, tp], [quan, du_an, phong_ngu, phong_vs, so_tang, mat_tien, duong_rong, huong])
    quan.change(doi_quan, [loai, tp, quan], [phuong, duong, du_an])
    du_an.change(doi_du_an, [loai, tp, quan, du_an, phuong], phuong)
    nut.click(dinh_gia, [loai, tp, quan, phuong, duong, du_an, dien_tich, phong_ngu, phong_vs, so_tang, mat_tien, duong_rong, huong, ngay], [ket_qua, bang])

if __name__ == "__main__":
    app.launch(server_name="127.0.0.1", server_port=int(os.environ.get("PORT", 7860)), inbrowser=False)
