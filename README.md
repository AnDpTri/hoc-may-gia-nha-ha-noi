# Dự báo bất động sản dựa trên đặc điểm nhà ở

Tiểu luận học phần Học máy. Sinh viên: Đặng Hoàng An (DTC235200939), lớp KHMT K22A, Trường Đại học Công nghệ Thông tin và Truyền thông.

Model dự đoán **giá rao** của chung cư, nhà và đất ở Hà Nội, TP.HCM, Đà Nẵng từ đặc điểm ghi trong tin. Đây không phải giá giao dịch.

Báo cáo: [bao_cao/bao_cao.pdf](bao_cao/bao_cao.pdf). Nhật ký: [GHI_CHU_THUYET_TRINH.md](GHI_CHU_THUYET_TRINH.md).

## Cài đặt

Cần Python 3.12. Chạy trong thư mục dự án:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

## Chạy demo

```powershell
.venv\Scripts\python demo\app.py
```

Mở http://127.0.0.1:7860. Demo cần các file `ket_qua/demo*`.

## Chạy lại từ đầu

1. Tải dữ liệu gốc (khoảng 1,7 GB): `.venv\Scripts\python tai_du_lieu.py`
2. Chạy lần lượt các notebook. Bắt buộc có 03 (lọc ba loại), 08 (bỏ tin trùng, lọc giá), 11 (chia tập). Các notebook khác để xem và giải thích.
3. Chạy các thí nghiệm. Lượt nào xong được ghi ngay vào `ket_qua/`; chạy lại thì bỏ qua lượt đã có, nên muốn chạy mới phải xóa file CSV tương ứng.

```powershell
.venv\Scripts\python thi_nghiem\chay.py kfold dac_trung tham_so hoc_dan moc_gia
.venv\Scripts\python thi_nghiem\cuoi.py
.venv\Scripts\python thi_nghiem\ve_ket_qua.py
.venv\Scripts\python thi_nghiem\ve_them.py
.venv\Scripts\python thi_nghiem\sinh_bang.py
```

Máy có card NVIDIA thì học bằng GPU, không có thì tự chuyển sang CPU và chậm hơn. Seed cố định là 42 (43 khi tách tập valid). CatBoost trên GPU có thể lệch rất nhỏ giữa các lần chạy.

## Các notebook

| File | Nội dung |
|---|---|
| 01 – 03 | Xem bảng gốc, lọc ba thành phố và ba loại |
| 04 – 06 | Bỏ tin không giá, chọn cột, xem số vô lý (06 là bước thử, đã thay bằng 08) |
| 07 | Phân bố giá mỗi m² |
| 08 – 10 | Làm sạch: bỏ tin trùng, lọc giá; kiểm tra tin trùng và diện tích |
| 11 | Chia tập train, valid, test |
| 12 – 13 | Model bản đầu và phân tích lỗi |
| 14 | 5-fold, bản để chạy trên Kaggle |
| 15 | Số liệu cho mục lựa chọn đặc trưng |
| 16 | Tổng hợp kết quả các thí nghiệm và model cuối |

## Các thư mục

| Thư mục | Nội dung |
|---|---|
| `thi_nghiem/` | Mã thí nghiệm: đặc trưng, model, 5-fold, dò siêu tham số, model cuối, vẽ hình |
| `ket_qua/` | Bảng kết quả (CSV) và file cho demo |
| `hinh/` | Hình dùng trong báo cáo |
| `demo/` | Chương trình minh họa |
| `bao_cao/` | Báo cáo PDF và mã nguồn LaTeX |
| `bai_cu/` | Bài làm chung nhóm trước đây, giữ để tham khảo, không dùng trong bài này |

## Nguồn dữ liệu

TiniX AI, [Vietnam Real Estates](https://huggingface.co/datasets/tinixai/vietnam-real-estates), Hugging Face, giấy phép CC BY-NC 4.0 (phi thương mại, phải ghi nguồn).

## Khai báo dùng AI

Trợ lý AI Claude đã hỗ trợ viết và chạy mã, đo số liệu, vẽ hình, soạn nhật ký và bản thảo báo cáo.
