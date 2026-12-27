"""Phần dùng chung: đọc dữ liệu, đặc trưng, ba model và cách chấm điểm."""
import os

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor, Pool
from sklearn.compose import make_column_transformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DU_LIEU = os.path.join(GOC, "du_lieu")
KET_QUA = os.environ.get("KET_QUA", os.path.join(GOC, "ket_qua"))
LOAI = ["chung_cu", "nha", "dat"]

# Đặc trưng số và chữ của bản đầu
SO = {"chung_cu": ["area", "ngay", "bedroom_count", "bathroom_count"],
      "nha": ["area", "ngay", "bedroom_count", "bathroom_count", "floor_count", "frontage_width"],
      "dat": ["area", "ngay", "frontage_width"]}
CHU = {"chung_cu": ["thanh_pho", "quan", "phuong", "du_an"],
       "nha": ["thanh_pho", "quan", "phuong"],
       "dat": ["thanh_pho", "quan", "phuong"]}
# Các cột từng để dành, thử thêm ở phần cải tiến
SO_THEM = {"chung_cu": [], "nha": ["road_width"], "dat": ["road_width"]}
CHU_THEM = {"chung_cu": ["duong", "huong_nha", "huong_ban_cong"], "nha": ["duong"], "dat": ["duong", "huong_nha"]}
KHU = {"chung_cu": "du_an", "nha": "phuong_duong", "dat": "phuong"}

COT_CAN = ["province_name", "district_name", "ward_name", "street_name", "project_name", "area", "bedroom_count",
           "bathroom_count", "floor_count", "frontage_width"]


def tao_dac_trung(d):
    """Từ bảng tin rao tạo các cột đặc trưng. Ô chữ trống ghi là 'không rõ', ô số trống để nguyên."""
    d = d.copy()
    chu = d[["province_name", "district_name", "ward_name", "street_name", "project_name", "house_direction", "balcony_direction"]].astype(object)
    chu = chu.where(chu.notna() & (chu != ""), "không rõ").astype(str)
    d["thanh_pho"] = chu["province_name"]
    d["quan"] = d["thanh_pho"] + " | " + chu["district_name"]      # Quận 7 của TP.HCM, không lẫn nơi khác
    d["phuong"] = d["quan"] + " | " + chu["ward_name"]
    d["phuong_duong"] = d["phuong"] + " | " + chu["street_name"]
    d["duong"] = d["quan"] + " | " + chu["street_name"]
    d["du_an"] = d["quan"] + " | " + chu["project_name"]
    d["huong_nha"], d["huong_ban_cong"] = chu["house_direction"], chu["balcony_direction"]
    d["ngay"] = (pd.to_datetime(d["published_at"], format="ISO8601") - pd.Timestamp("2025-06-01")).dt.days
    return d


def doc(ten):
    cot = list(dict.fromkeys(COT_CAN + ["house_direction", "balcony_direction", "road_width", "price", "published_at", "tap", "ma_tin"]))
    d = pd.read_parquet(os.path.join(DU_LIEU, f"{ten}_chia.parquet"), columns=cot)
    d["can"] = d.groupby(COT_CAN, dropna=False).ngroup()
    d = tao_dac_trung(d).drop(columns=["province_name", "district_name", "ward_name", "street_name", "project_name",
                                       "house_direction", "balcony_direction", "published_at"])
    for c in ["thanh_pho", "quan", "phuong", "phuong_duong", "duong", "du_an", "huong_nha", "huong_ban_cong"]:
        d[c] = d[c].astype("category")
    return d


def cham(that, doan):
    that, doan = np.asarray(that, float), np.asarray(doan, float)
    lech = np.abs(doan - that)
    return {"MAPE": (lech / that).mean() * 100, "MdAPE": np.median(lech / that) * 100,
            "MAE_ty": lech.mean() / 1e9, "RMSE_ty": np.sqrt((lech ** 2).mean()) / 1e9}


def baseline(train, khac, khu):
    """Diện tích nhân trung vị giá mỗi m² của khu; không có khu thì lùi ra quận, rồi thành phố."""
    gia_m2 = train["price"] / train["area"]
    doan = pd.Series(np.nan, index=khac.index)
    for cap in [khu, "quan", "thanh_pho"]:
        doan = doan.fillna(khac[cap].astype(str).map(gia_m2.groupby(train[cap].astype(str)).median()))
    return (doan * khac["area"]).to_numpy()


def tuyen_tinh(train, khac, so, chu, cat_duoi=False):
    """Hồi quy tuyến tính (Ridge, alpha=1) trên log giá. cat_duoi: ép giá trị số vào khoảng 0,1% - 99,9% của train."""
    def chuan_bi(x):
        x = x[so + chu].copy()
        if cat_duoi:
            for c in so:
                x[c] = x[c].clip(*nguong[c])
        x["log_dt"] = np.log(x["area"])
        x[chu] = x[chu].astype(str)
        return x
    nguong = {c: train[c].quantile([0.001, 0.999]).to_numpy() for c in so}
    buoc_so = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler())
    m = make_pipeline(make_column_transformer((buoc_so, so + ["log_dt"]), (OneHotEncoder(handle_unknown="ignore"), chu)), Ridge(alpha=1.0))
    m.fit(chuan_bi(train), np.log(train["price"]))
    return [np.exp(m.predict(chuan_bi(x))) for x in khac]


def bang_cat(x, cot, chu):
    x = x[cot].copy()
    x[chu] = x[chu].astype(str)
    return x


def catboost(train, so, chu, so_cay, valid=None, dung_som=None, **tham_so):
    """CatBoost trên log giá, chạy GPU; hết bộ nhớ GPU thì chuyển sang CPU."""
    cot = so + chu
    p = dict(iterations=so_cay, learning_rate=0.1, depth=8, loss_function="RMSE", random_seed=42, verbose=0,
             allow_writing_files=False) | tham_so
    hoc = Pool(bang_cat(train, cot, chu), np.log(train["price"]), cat_features=chu)
    kiem = None if valid is None else Pool(bang_cat(valid, cot, chu), np.log(valid["price"]), cat_features=chu)
    for thiet_bi in os.environ.get("THIET_BI", "GPU,CPU").split(","):
        try:
            m = CatBoostRegressor(task_type=thiet_bi, thread_count=10, **p)
            m.fit(hoc, eval_set=kiem, early_stopping_rounds=dung_som if kiem is not None else None)
            return m
        except Exception as e:
            if thiet_bi == "CPU" or not any(s in str(e).lower() for s in ("memory", "no cuda-capable")):
                raise
            print("Không dùng được GPU, chuyển sang CPU", flush=True)


def doan_cat(m, x, so, chu):
    return np.exp(m.predict(bang_cat(x, so + chu, chu)))


def chia_vong(d, khu, so_vong, seed=42):
    """Trong mỗi khu, xáo tin rồi phát lần lượt vào các phần."""
    boc = np.random.default_rng(seed)
    nhom = d.groupby(khu, observed=True).ngroup()
    thu_tu = pd.Series(boc.random(len(d)), index=d.index).groupby(nhom).rank(method="first").astype(int)
    return (thu_tu + boc.integers(0, so_vong, nhom.max() + 1)[nhom]) % so_vong
