# Nhật ký và ghi chú làm báo cáo, thuyết trình

Đề tài: Dự báo bất động sản dựa trên đặc điểm nhà ở (hướng mới, làm một mình).
Ghi theo ngày thật.

**Khai báo AI:** trợ lý AI (Claude) tìm nguồn, viết và chạy mã, đo số liệu, giải thích, đề xuất
và soạn nhật ký này. Tôi đọc kết quả, đặt câu hỏi và quyết định hướng đi.

---

## 1. Nhật ký

### 27/12/2026

| # | Đã làm | Thấy gì | Quyết định | Ở đâu |
|---|---|---|---|---|
| 1 | Tìm bộ dữ liệu có giá bán thật | Nước ngoài có (Singapore, Anh, Dubai...), Việt Nam chưa tìm được bộ từng căn nào tải được | Dùng dữ liệu Việt Nam, chấp nhận giá rao | – |
| 2 | Tải bảng gốc TiniX | 3.500.744 tin, 19 cột, đăng từ 6/2025 đến 3/2026 | Làm lại từ dữ liệu thô, không dùng kết quả bài nhóm cũ | `raw_parquet/` |
| 3 | Mở 5 dòng đầu | Nhiều ô trống; giá lưu dạng chữ; tiêu đề ghi "6 tầng" mà ô số tầng trống | – | `01_xem_bang.ipynb` |
| 4 | Tách theo loại trước khi đếm ô trống (**ý của tôi**, AI định đếm gộp) | Số tầng trống 76,9% nếu gộp, nhưng đất 99,8%, chung cư 99,9%, nhà chỉ 58,8% | Luôn xét riêng từng loại | `01_xem_bang.ipynb` |
| 5 | Chỉ giữ Hà Nội, TP.HCM, Đà Nẵng | Còn 2.684.041 tin | Làm ba thành phố | `02_ba_thanh_pho.ipynb` |
| 6 | Chọn loại (**ý của tôi**) | Nhà, đất, chung cư chiếm 93% số tin; shophouse quá ít, biệt thự bị gộp với liền kề | Chỉ dùng nhà, đất, chung cư: 2.495.104 tin | `03_loc_ba_loai.ipynb` |
| 7 | Xem số nhỏ nhất, lớn nhất | Có căn hộ 2.000 đồng, căn hộ 82 triệu m² | Phải dọn (chưa làm) | `03_loc_ba_loai.ipynb` |
| 8 | Bỏ tin chung cư không có giá | Bỏ 68.569, còn 545.698 tin | Bỏ hẳn, không tự điền giá | `04_don_chung_cu.ipynb` |
| 9 | Kiểm tra tên dự án có ảnh hưởng đến giá không (**câu hỏi của tôi**) | Cùng quận, cùng cỡ căn, giá ở giữa từ 3,75 đến 8,8 tỷ tùy dự án | Giữ cho chung cư, bỏ ở nhà và đất | `05_chon_cot.ipynb` |
| 10 | Xét từng cột cho từng loại (**ý của tôi**) | Mỗi loại có bộ thông tin riêng | Chốt ở mục 3: chỉ dùng nhóm "Dùng", nhóm "Thử" để sau (**tôi quyết**) | `05_chon_cot.ipynb` |
| 11 | Phác hướng slide (**ý của tôi**) | – | Trang 1: bài toán. Trang 2: dữ liệu và đặc trưng | – |
| 12 | Xếp thứ tự dọn dữ liệu (**ý của tôi**) | Sai kiểu, vô lý, trùng lặp là việc chắc chắn phải làm; điền ô thiếu, đổi chữ thành số có nhiều cách | Làm việc chắc chắn trước, việc có nhiều cách để sau | – |
| 13 | Xem tin có giá, diện tích vô lý | Nhiều tin gõ sai đơn vị, sai dấu phẩy, hoặc ghi tiền đặt cọc vào ô giá | AI đề xuất ngưỡng theo cảm giác, **tôi không đồng ý vì không có lý do**; phải tìm căn cứ trước. Chưa xóa tin nào | `06_so_vo_ly.ipynb` |
| 14 | Tìm mốc giá cao nhất cho chung cư | So giá tiêu đề với ô giá: tới 250 tỷ khớp từ 85% trở lên, trên 250 tỷ không còn đủ bằng chứng | **Bỏ chung cư trên 250 tỷ (tôi chốt)**: bỏ 147 tin, còn 545.551 | `06_so_vo_ly.ipynb` |
| 15 | Xem lại mốc giá chung cư theo giá mỗi m² (**ý của tôi**: đầu rẻ chia theo m² thì đầu đắt cũng phải vậy) | Mốc 250 tỷ bỏ oan căn to giá hợp lý, bỏ sót căn nhỏ gõ nhầm | **Thay mốc 250 tỷ** bằng khoảng 14 triệu – 1 tỷ mỗi m²: bỏ 673 tin, còn 545.025 | `06_so_vo_ly.ipynb` |
| 16 | Vẽ phổ giá mỗi m², mỗi loại một hình, mỗi thành phố một tầng (**ý của tôi**) | Hai mốc của chung cư đúng ở cả ba nơi. Nhà ở Hà Nội đắt hẳn: ở giữa 249 triệu/m², TP.HCM 130, Đà Nẵng 99 | Giữ mốc chung cho ba thành phố; nhà và đất chưa chọn mốc | `07_pho_gia.ipynb`, `hinh/02` đến `04` |
| 17 | Đòi một công thức chung cho cả ba loại và so vài công thức (**ý của tôi**) | Tukey theo số lần, MAD, cắt 0,1% đều bỏ dưới 0,25%; các cách khác bỏ oan nhiều hơn hẳn | **Dùng Tukey theo số lần cho cả ba loại (tôi chốt)**, thay các mốc ở bước 14, 15 | `08_loc_gia.ipynb` |
| 18 | AI kiểm tra lại phép so với tiêu đề | Khi tiêu đề lệch ô giá, phần lớn ô giá vẫn hợp lý; số trong tiêu đề là tiền giảm, trả trước, cho thuê | Chỉ dùng tiêu đề để xác nhận ô giá đúng, không dùng để kết luận ô giá sai | – |
| 19 | Xem tin trùng là đăng lại hay căn khác nhau | Lời văn giống từ một nửa trở lên: đất 82%, nhà 74%, chung cư 53% | Trùng là mọi ô giống hệt nhau, kể cả giá; mỗi nhóm giữ một tin | `09_tin_trung.ipynb` |
| 20 | Đổi thứ tự: bỏ trùng trước, lọc giá sau (**ý của tôi**) | Tin trùng làm một căn được đếm nhiều lần khi tính mốc giá. So hai thứ tự chỉ khác 270 tin | **Làm lại theo thứ tự mới (tôi chốt)**, còn 1.714.103 tin | `08_loc_gia.ipynb` |
| 21 | Kiểm tra diện tích vô lý | Căn rất rộng phần lớn có thật; lỗi còn ít, chủ yếu ở đất dưới 20 m² và nhà dưới 20 m² | **Không lọc thêm (tôi chốt)** | `10_dien_tich.ipynb` |
| 22 | Chia tập train và test theo từng địa chỉ (**ý của tôi**) | Giá mỗi m² ở giữa của hai phần gần như bằng nhau; địa chỉ chỉ có 1 tin rất ít | **Mỗi địa chỉ bốc ngẫu nhiên 20% làm test (tôi chốt)** | `11_train_valid_test.ipynb`, `hinh/05` đến `07` |
| 23 | Chọn model (**ý của tôi**: nói một model thôi) | CatBoost nhận được ô trống và chữ | Trình bày CatBoost và baseline; hồi quy tuyến tính chạy thêm để dự phòng | – |
| 24 | Hỏi có cần tập valid không (**câu hỏi của tôi**) | CatBoost cần valid để biết dừng ở cây thứ mấy; dùng test để quyết thì điểm đẹp giả | **Chia 70/10/20 (tôi chốt)**, valid cắt từ train, test giữ nguyên | `11_train_valid_test.ipynb` |
| 25 | Cho baseline, hồi quy tuyến tính, CatBoost học và chấm trên test | CatBoost tốt nhất ở cả ba loại; chung cư dễ đoán nhất, đất khó nhất | Lấy đây làm kết quả bản đầu, chưa dò tham số | `12_model.ipynb`, `ket_qua/` |
| 26 | Xem CatBoost sai ở đâu | Vài tin đất trật nặng nhất do người đăng ghi giá mỗi m² vào ô giá cả lô, nhưng đếm lại thì kiểu này rất ít; tin càng thiếu ô càng khó đoán | **Để nguyên, không lọc thêm (tôi chốt)** | `13_phan_tich_loi.ipynb` |
| 27 | Cho học lại với 5-fold trên train và valid (**ý của tôi**) | CatBoost thấp nhất ở cả 5 vòng của cả ba loại; điểm các vòng rất gần nhau | Chạy trên máy (Kaggle không dùng nữa), 2.000 cây mỗi vòng, test không dùng | `thi_nghiem/chay.py`, `ket_qua/kfold.csv` |
| 28 | Thêm và bớt đặc trưng, dò siêu tham số, đường cong học, thử mốc lọc giá (**AI tự làm** khi tôi nghỉ) | Tên đường và độ rộng đường giúp nhà, đất; ở chung cư gần như không đổi. Đổi mốc lọc giá hầu như không ảnh hưởng | Chọn cấu hình theo điểm valid và 3-fold, không xem test | `thi_nghiem/chay.py`, `16_ket_qua.ipynb` |
| 29 | Học model cuối theo cấu hình tốt nhất trên train và valid, chấm trên test (**AI tự làm** khi tôi nghỉ) | MAPE test: chung cư 10,70, nhà 22,55, đất 35,52, đều tốt hơn bản đầu; model đất vẫn học vẹt | Lấy làm kết quả cuối | `thi_nghiem/cuoi.py`, `ket_qua/diem_cuoi.csv` |
| 30 | Làm demo, vẽ hình kết quả, soạn bản thảo báo cáo (**AI tự làm** khi tôi nghỉ) | – | Tôi phải đọc và sửa lại trước khi nộp | `demo/app.py`, `bao_cao/` |
| 31 | Thêm sáu biểu đồ (bản đồ nhiệt, biểu đồ hộp, phân bố sai số), phóng to chữ hình cũ, sửa bìa, tách phụ lục khai báo AI (**tôi yêu cầu**, AI vẽ và viết nhận xét) | Giá nhà ở Quận 1 gần gấp bốn Quận 12; tin TP.HCM hay bỏ trống quận nhất | Không huấn luyện lại, kết quả giữ nguyên | `thi_nghiem/ve_them.py`, `hinh/18` đến `23` |
| 32 | So mục lục với một nhóm khác rồi sửa bố cục (**tôi yêu cầu**, AI viết) | Chương 2 cũ dùng số liệu đã làm sạch trước khi giới thiệu dữ liệu | Chương 1 thêm lý thuyết; dữ liệu chuyển sang Chương 2; thêm mục Thảo luận và Phụ lục D | `bao_cao/`, `thi_nghiem/sinh_bang.py` |
| 33 | Đổi từ ngữ sang thuật ngữ chuẩn, viết gạch đầu dòng thành đoạn văn (**tôi yêu cầu**, AI viết) | – | Số liệu giữ nguyên | `bao_cao/` |

---

## 2. Dữ liệu đang có

| | Hà Nội | TP.HCM | Đà Nẵng | Tổng | Trong đó có giá |
|---|---|---|---|---|---|
| Chung cư | 303.589 | 279.948 | 30.730 | 614.267 | 545.698 |
| Nhà | 549.408 | 842.922 | 49.054 | 1.441.384 | 1.367.559 |
| Đất | 181.534 | 162.110 | 95.809 | 439.453 | 402.225 |

Căn ở giữa (trung vị), tính trên tin có giá, **trước khi dọn số vô lý**:

| | Hà Nội | TP.HCM | Đà Nẵng |
|---|---|---|---|
| Chung cư | 6,5 tỷ / 80 m² | 5,0 tỷ / 75 m² | 4,4 tỷ / 65 m² |
| Nhà | 12,3 tỷ / 49 m² | 8,1 tỷ / 68 m² | 8,7 tỷ / 91 m² |
| Đất | 5,8 tỷ / 81 m² | 7,5 tỷ / 117 m² | 8,9 tỷ / 120 m² |

Dùng trung vị thay vì trung bình vì vài con số gõ nhầm rất lớn kéo lệch trung bình.

---

## 3. Chọn cột cho từng loại (chốt 27/12/2026)

Bản đầu chỉ dùng nhóm "Dùng": chung cư 8 cột, nhà 9 cột, đất 6 cột. Nhóm "Thử" để sau.
Các cột được chọn theo lý lẽ và tỷ lệ có ghi; riêng tên dự án đã có số liệu chứng minh.
Các cột khác sẽ kiểm tra lại khi cho máy học.

Ba câu hỏi: loại này có thông tin đó không, có đủ người ghi không, có dính đến giá không.
Số trong ngoặc là % tin có ghi, tính trên tin có giá.

| Cột | Chung cư | Nhà | Đất |
|---|---|---|---|
| Diện tích | Dùng (100) | Dùng (100) | Dùng (100) |
| Quận | Dùng (93) | Dùng (99) | Dùng (97) |
| Phường | Dùng (76) | Dùng (90) | Dùng (90) |
| Thành phố, ngày đăng | Dùng (100) | Dùng (100) | Dùng (100) |
| Dự án | Dùng (86) | Bỏ (1) | Bỏ (4) |
| Phòng ngủ | Dùng (94) | Dùng (64) | Bỏ |
| Phòng vệ sinh | Dùng (91) | Dùng (58) | Bỏ |
| Số tầng | Bỏ | Dùng (41) | Bỏ |
| Mặt tiền | Bỏ | Dùng (60) | Dùng (73) |
| Đường trước nhà | Bỏ | Thử (21) | Thử (31) |
| Tên đường | Thử (53) | Thử (79) | Thử (49) |
| Hướng nhà | Thử (41) | Bỏ (16) | Thử (36) |
| Hướng ban công | Thử (40) | Bỏ (9) | Bỏ |
| Chiều sâu | Bỏ | Bỏ (1) | Bỏ (1) |

"Thử" nghĩa là sẽ cho máy học hai lần, có và không có cột đó, rồi so kết quả.

**Bằng chứng về tên dự án** (chung cư, giá mỗi m², các dự án có từ 10 tin):

| Chỉ biết | Đoán bằng trung vị thì thường lệch |
|---|---|
| Thành phố | 22,6% |
| Quận | 17,4% |
| Dự án | 8,1% |

Đo trên chính các tin đang có, nên đây chưa phải độ chính xác khi đoán căn mới.

---

## Chia tập train, valid và test (chốt 27/12/2026)

Mỗi địa chỉ bốc ngẫu nhiên 20% số tin làm test, 10% làm valid, còn lại khoảng 70% là train
(chia phân tầng theo địa chỉ, seed 42 và 43). Địa chỉ chỉ có 1 tin thì vào train. Ô địa chỉ trống coi là "không rõ".

| | Địa chỉ | Train | Valid | Test | Giá mỗi m² ở giữa: train / valid / test (triệu) |
|---|---|---|---|---|---|
| Chung cư | dự án | 229.200 | 32.745 | 65.491 | 75,0 / 75,1 / 75,0 |
| Nhà | phường + đường | 797.131 | 112.735 | 225.899 | 175,0 / 175,6 / 175,9 |
| Đất | phường | 175.650 | 25.068 | 50.184 | 70,0 / 69,7 / 69,8 |

Train để model học. Valid để chỉnh model và chọn lúc dừng. Test chỉ chấm điểm một lần cuối.

**Vì sao chia theo địa chỉ:** máy không hiểu chữ, địa chỉ chưa học thì chịu. Chia thế này thì địa chỉ nào trong tập test
cũng đã có trong tập train, và khu ít tin không bị dồn hết về một bên.

**Hạn chế:** điểm chỉ nói về những khu máy đã biết, dễ hơn đời thật một chút. Tập test trộn cả tin cũ lẫn tin mới nên
không đo được khả năng đoán giá tương lai. Cùng một căn rao hai giá có thể nằm ở cả hai tập; cần báo cáo thêm điểm riêng
trên những căn máy chưa gặp.

---

## Model (chốt 27/12/2026)

- **Baseline:** giá đoán = diện tích × trung vị giá mỗi m² của các tin train cùng khu.
  Khu: chung cư là dự án, nhà là phường + đường, đất là phường. Không có tin train cùng khu thì lùi ra quận, rồi thành phố.
- **CatBoost:** model chính. Ô số trống để nguyên, ô chữ trống ghi "không rõ".
- **Hồi quy tuyến tính:** chạy thêm để dự phòng.

Chấm điểm: MAPE (trung bình lệch bao nhiêu %) và MdAPE (tin ở giữa lệch bao nhiêu %).

### Kết quả bản đầu trên test (chưa dò tham số)

| MAPE (%) | Baseline | Hồi quy tuyến tính | CatBoost | CatBoost, căn chưa gặp |
|---|---|---|---|---|
| Chung cư | 15,3 | 13,4 | **11,1** | 13,6 |
| Nhà | 30,2 | 93.360 (bỏ 1 tin: 30,4) | **24,2** | 24,6 |
| Đất | 51,6 | 44,5 | **38,0** | 43,4 |

| MdAPE (%) | Baseline | Hồi quy tuyến tính | CatBoost |
|---|---|---|---|
| Chung cư | 9,9 | 8,4 | **7,0** |
| Nhà | 19,1 | 20,7 | **15,9** |
| Đất | 22,8 | 23,5 | **19,5** |

"Căn chưa gặp" là căn không có trong train, kể cả với giá khác. Học trên RTX 3050: chung cư 241 giây, nhà 670 giây, đất 270 giây.

**Một tin làm hỏng hồi quy tuyến tính:** nhà 2 tầng ở Hóc Môn, ô số tầng ghi 255. Model tuyến tính nhân thẳng con số đó
nên ra giá khổng lồ. CatBoost chỉ hỏi "trên bao nhiêu tầng", nên không bị ảnh hưởng.

### Máy sai ở đâu (CatBoost, test)

- **Đất:** 1,5% số tin bị đoán cao gấp 3 lần giá rao trở lên. Bỏ nhóm này thì MAPE của đất từ 38,0% còn 26,5%.
  Trong các tin trật nặng nhất có tin ghi giá mỗi m² vào ô giá cả lô, ví dụ tiêu đề "215 triệu/m²", lô 134 m²,
  ô giá ghi 0,215 tỷ, máy đoán 49,4 tỷ. Đếm bằng quy tắc không dùng máy đoán (tiêu đề hoặc mô tả ghi "X triệu/m²" và ô giá cũng đúng X triệu):
  chỉ 63 tin đất và 1 tin nhà, trong đó 12 tin thuộc test. Đây không phải nguyên nhân chính của sai số ở đất;
  phần còn lại chưa rõ nguyên nhân.
- **Tin thiếu ô khó đoán hơn:** nhà ghi đủ ô MAPE 17,4%, thiếu 3 ô 28,3%, thiếu 5 ô 36,5%.
- **Căn rẻ nhất và đắt nhất khó đoán hơn căn tầm trung** ở cả ba loại.
- **Thành phố:** chung cư Hà Nội dễ đoán nhất (9,0%), TP.HCM 13,5%, Đà Nẵng 12,4%.

**Còn hở:** các cột số tầng, số phòng, mặt tiền
chưa được lọc giá trị vô lý (ví dụ mặt tiền 9.080.000 m).

### 5-fold (trung bình ± độ lệch chuẩn, MAPE %)

| | Baseline | Hồi quy tuyến tính | CatBoost |
|---|---|---|---|
| Chung cư | 15,33 ± 0,08 | 13,28 ± 0,07 | **11,76 ± 0,08** |
| Nhà | 30,34 ± 0,16 | 30,32 ± 0,11 | **24,95 ± 0,11** |
| Đất | 51,52 ± 1,48 | 44,32 ± 1,06 | **38,41 ± 0,96** |

### Thêm và bớt đặc trưng (MAPE trên valid, 1.000 cây)

- Bỏ vị trí: chung cư tăng 19,9 điểm, nhà 15,9, đất 62,9. Bỏ diện tích: 5,5 / 15,4 / 18,7. Bỏ tên dự án ở chung cư: 6,2.
- Thêm cột để dành: nhà 25,18 xuống 23,93; đất 38,36 xuống 35,77; chung cư 12,55 xuống 12,37 (gần bằng độ lệch khi chạy lại, khoảng 0,1).

### Dò siêu tham số, đường cong học, mốc lọc giá

- 8 cấu hình, 3-fold: chung cư và đất hợp với cây sâu 10, phạt L2 bằng 1 (giảm 0,56 và 0,47 điểm); nhà giữ cấu hình cũ.
- Gấp đôi dữ liệu lần cuối chỉ giảm 0,5 / 0,3 / 0,8 điểm (chung cư / nhà / đất).
- Mốc lọc 2, 3, 4 bước chỉ lệch nhau nhiều nhất 0,28 điểm nên giữ 3 bước.

### Model cuối (test)

| MAPE (%) | Baseline | Hồi quy tuyến tính | CatBoost bản đầu | CatBoost bản cuối | Bản cuối, căn chưa gặp |
|---|---|---|---|---|---|
| Chung cư | 15,30 | 13,15 | 11,10 | **10,70** | 13,11 |
| Nhà | 30,19 | 28,75 | 24,15 | **22,55** | 22,99 |
| Đất | 51,61 | 41,26 | 37,99 | **35,52** | 40,92 |

- MdAPE bản cuối: 6,65 / 14,55 / 17,71.
- Train và valid: chung cư 8,50 / 10,81; nhà 20,82 / 22,43; đất 23,65 / 34,09. Đất học vẹt rõ.
- RMSE của CatBoost ở chung cư (28,96 tỷ) cao hơn baseline (6,54 tỷ) vì một tin 88.742 m² giá 7.099 tỷ, có vẻ là cả dự án. Bỏ ba tin lệch nhất của mỗi model thì CatBoost còn 2,60, baseline 2,98.

### Demo

Để trống phường thì model từng đoán đất Cầu Giấy quá rẻ, vì tin bỏ trống phường ở đó thường là tin rẻ. Đã sửa: thiếu địa chỉ thì
dự đoán ở các địa chỉ có thật trong khu rồi lấy trung vị.

---

## 4. Vấn đề của dữ liệu cần nói khi trình bày

### Giá rao không phải giá bán
Là giá người bán mong muốn, không biết đã bán được chưa và bán bao nhiêu.
Chỉ được kết luận về giá rao.

### Giá và diện tích vô lý
Ví dụ thật (tiêu đề so với ô dữ liệu):

| Tiêu đề ghi | Ô dữ liệu ghi | Lỗi |
|---|---|---|
| Căn hộ 2,6 tỷ | 2.600 tỷ | Thừa 3 số 0 |
| Căn hộ 10,5 tỷ | 10,5 triệu | Thiếu 3 số 0 |
| Căn hộ 86 m² | 8,6 m² | Sai dấu phẩy |
| Căn hộ 155 m², 3 phòng ngủ | 3 m² | Có vẻ điền nhầm số phòng |

**Quy tắc chung cho cả ba loại: Tukey theo số lần**, tính trên giá mỗi m².

- Q1: một phần tư số căn rẻ hơn mức này. Q3: một phần tư số căn đắt hơn mức này. k = Q3 / Q1.
- Mốc dưới = Q1 / k³, mốc trên = Q3 × k³. Tin nằm ngoài hai mốc thì bỏ. Tính sau khi đã bỏ tin trùng.
- Đây là hàng rào ngoài của Tukey (3 lần khoảng tứ phân vị) tính trên logarit của giá.

| | Mốc dưới (mỗi m²) | Mốc trên (mỗi m²) | Bỏ quá rẻ | Bỏ quá đắt | Còn lại | Tỷ lệ bỏ |
|---|---|---|---|---|---|---|
| Chung cư | 13,0 triệu | 434 triệu | 478 | 974 | 327.436 | 0,44% |
| Nhà | 9,0 triệu | 3,18 tỷ | 1.928 | 267 | 1.135.765 | 0,19% |
| Đất | 1,1 triệu | 4,32 tỷ | 594 | 65 | 250.902 | 0,26% |

Hình: `hinh/02` đến `04`. Hai mốc tính chung cho ba thành phố.

**Vì sao xét giá mỗi m²:** căn to đắt hơn căn nhỏ là bình thường, phải chia ra mới so được.

**Vì sao tính theo số lần, không theo tiền:** giá lệch về phía đắt; tính theo tiền thường thì bỏ oan nhiều hơn hẳn (bảng dưới).

**So các công thức.** Tin có giá trong tiêu đề khớp ô giá (lệch không quá 15%) thì ô giá nhiều khả năng đúng; bỏ những tin đó là bỏ oan.

| Công thức | Bỏ tổng cộng | Bỏ oan tin đã khớp |
|---|---|---|
| MAD, 5 lần | 3.368 (0,20%) | 553 |
| Cắt 0,1% mỗi đầu | 3.437 (0,20%) | 762 |
| **Tukey theo số lần** | 4.306 (0,25%) | 834 |
| Trung bình ± 3 độ lệch chuẩn (theo số lần) | 14.079 (0,82%) | 4.385 |
| Tukey theo tiền thường | 25.003 (1,46%) | 11.880 |

Tukey không phải cách ít bỏ oan nhất. Chọn vì là quy tắc có sẵn, dùng chung được cho ba loại, dễ giải thích,
và chênh lệch với hai cách đứng trên là nhỏ.

**Vì sao phải lọc:** chỉ 84 tin chung cư trên 1.000 tỷ đã đẩy giá trung bình từ 7,68 lên 12,48 tỷ.

**Hạn chế:** tin bị bỏ là tin quá khác số đông, không phải tin nào cũng ghi sai. Căn hộ siêu sang trên 434 triệu/m²
và một ít nhà rẻ vùng quê bị bỏ dù có thể thật, nên mô hình chỉ dành cho nhà đất phổ thông.
Lỗi nhỏ nằm trong khoảng giữ lại vẫn còn.

**Cần làm khi có mô hình:** thử mốc chặt hơn và lỏng hơn, xem kết quả có phụ thuộc vào mốc không.

### Diện tích: đã kiểm tra, không lọc thêm
Diện tích vô lý là ô ghi sai, không phải ô ghi to. So với số m² trong tiêu đề (lệch không quá 10% là khớp), căn rất rộng
khớp khoảng 95%, nên nếu dùng công thức lọc giá cho diện tích thì sẽ bỏ oan hơn 11 nghìn tin.
Lỗi còn lại chủ yếu ở đầu nhỏ: đất dưới 20 m² (134 tin, khớp 12%), nhà dưới 8 m² (248 tin, khớp 44%)
và nhà 8 – 20 m² (13.533 tin, khớp 79%). Nhóm cuối có thể còn tới khoảng 2.800 tin lệch, tức khoảng 0,2% số nhà;
chưa biết bao nhiêu trong đó là sai thật, vì tiêu đề có khi ghi diện tích sử dụng. Đây là một hạn chế cần nêu.
Lỗi không nhiều vì ghi sai diện tích làm giá mỗi m² lệch hẳn, nên bước lọc giá đã loại nhiều tin.

### Nhiều tin trùng
**Trùng** là mọi ô giống hệt nhau, kể cả giá: thành phố, quận, phường, đường, dự án, giá, diện tích, phòng ngủ,
phòng vệ sinh, số tầng, mặt tiền. Khác một ô là không trùng. Không xét tiêu đề, mô tả, ngày đăng.

| | Tin có giá | Tin trùng bị bỏ | Còn sau bỏ trùng | Còn sau lọc giá |
|---|---|---|---|---|
| Chung cư | 545.698 | 39,7% | 328.888 | 327.436 |
| Nhà | 1.367.559 | 16,8% | 1.137.960 | 1.135.765 |
| Đất | 402.225 | 37,5% | 251.561 | 250.902 |

**Vì sao trùng.** So lời văn mô tả của 1.500 cặp tin trùng mỗi loại:

| | Giống từ một nửa trở lên | Khác hẳn |
|---|---|---|
| Đất | 82% | 16% |
| Nhà | 74% | 23% |
| Chung cư | 53% | 44% |

Lời văn giống thì nhiều khả năng là đăng lại. Lời văn khác thì không rõ: có thể nhiều người cùng rao một căn,
cũng có thể là các căn khác nhau cùng thiết kế.

**Vì sao chỉ giữ một tin:** với máy, hai tin giống hệt nhau là cùng câu hỏi, cùng đáp án. Giữ cả hai không dạy thêm gì,
mà nếu một tin nằm ở phần kiểm tra thì thành lộ đề, điểm đẹp giả.

**Còn hở:** cùng một căn đăng lại với giá đã đổi thì không tính là trùng. Phải xử lý khi chia phần học và phần kiểm tra.

### Cột và chữ trong tin có khi nói khác nhau
Thấy khi đọc 8 tin: có tin cột ghi 2 phòng ngủ mà mô tả ghi 3. Chưa biết phổ biến đến đâu.

---

### Từ dùng trong báo cáo

| Báo cáo viết | Nghĩa dễ hiểu |
|---|---|
| Quá khớp (overfitting) | Học vẹt: đúng trên dữ liệu đã học, sai trên dữ liệu mới |
| Chưa khớp (underfitting) | Mô hình quá đơn giản, sai cả trên dữ liệu đã học |
| Giá trị mục tiêu | Đáp án cần đoán, ở đây là giá rao |
| Giá trị thiếu | Ô bị bỏ trống |
| Đặc trưng phân loại | Cột chữ, như tên quận, tên dự án |
| Tối ưu siêu tham số | Dò độ sâu, tốc độ học, mức phạt |
| Mẫu chưa gặp | Căn mà tập train không có tin nào giống hệt |
| Loại nhầm | Bỏ oan tin có giá đúng |

## 5. Câu hỏi có thể bị hỏi

**Sao không dùng giá bán thật?**
Đã tìm nhưng chưa có bộ từng căn nào của Việt Nam tải được, nên dùng giá rao và chỉ kết luận về giá rao.

**Sao tách loại trước khi kiểm tra dữ liệu thiếu?**
Đất không có số tầng, ô trống ở đó không phải lỗi. Gộp lại sẽ thấy trống 77% và bỏ nhầm cột quan trọng của nhà.

**Sao bỏ tin không có giá mà không điền vào?**
Giá là thứ cần đoán. Tự điền là tự bịa đáp án rồi bắt máy học theo.

**Sao có tin ghi giá trong tiêu đề mà không lấy lại?**
Có 11.291 tin chung cư như vậy, nhưng số đó có thể là tiền trả trước chứ không phải giá căn, và số tin còn lại đã đủ nhiều.

**Ngưỡng lọc giá ở đâu ra?**
Dùng một công thức có sẵn, quy tắc Tukey, cho cả ba loại; không tự chọn con số. Đã so với bốn cách khác.

**Bỏ như vậy có mất căn thật không?**
Có, một ít, chủ yếu là căn hộ siêu sang và nhà rẻ vùng quê. Tổng số bỏ là 0,25%. Mô hình chỉ dành cho nhà đất phổ thông.

**Sao mỗi loại một mốc khác nhau?**
Cùng một công thức, nhưng giá mỗi m² của chung cư, nhà và đất vốn khác nhau nên ra số khác nhau.

**Sao em biết đó là tin trùng, không phải hai căn khác nhau?**
Không khẳng định là cùng một căn. Nhưng với máy chúng giống hệt nhau, giữ cả hai chỉ làm điểm đẹp giả.

**Sao bỏ trùng trước rồi mới lọc giá?**
Mốc giá dựa vào việc đếm căn, tin trùng làm một căn được đếm nhiều lần. Đã thử cả hai thứ tự, chỉ khác 270 tin.

**Sao không đặt mốc theo giá cả căn?**
Đã thử, nhưng nó bỏ oan căn rất rộng mà giá mỗi m² hợp lý, và bỏ sót căn nhỏ bị gõ nhầm.

**Tên dự án thì liên quan gì đến giá?**
Nó gói nhiều thứ không có cột riêng: vị trí cụ thể, nhà mới hay cũ, chủ đầu tư, tiện ích.

**Sao bỏ trống ô mà CatBoost vẫn chạy được?**
Với cột số, CatBoost coi ô trống là nhỏ hơn mọi giá trị khác và luôn thử một nhát cắt tách riêng nhóm trống. Với cột chữ, ô trống là một tên riêng "không rõ".

**Sao RMSE của CatBoost ở chung cư lại cao hơn baseline?**
RMSE bình phương độ lệch nên một tin khổng lồ quyết định gần hết. MAPE, MdAPE và MAE của CatBoost đều thấp nhất.

**Có xem test trước khi cải tiến không?**
Có, bản đầu đã chấm và phân tích lỗi trên test. Cấu hình cuối chọn theo valid và 3-fold, nhưng vẫn phải nêu đây là một hạn chế.

---

## 6. Việc còn lại

- [x] Chốt bảng chọn cột
- [x] Giá vô lý của cả ba loại: Tukey theo số lần
- [x] Khi có mô hình: thử mốc chặt hơn, lỏng hơn
- [x] Diện tích: đã kiểm tra, không lọc thêm
- [ ] Tin sai loại: rao bán cả tòa nhà cho thuê nhưng xếp vào chung cư (đã thấy ở Hà Nội, Đà Nẵng, chưa đếm)
- [x] Bỏ tin không giá ở cả ba loại
- [x] Bỏ tin trùng, mỗi nhóm giữ một tin
- [x] Chia tập train, valid, test theo địa chỉ, 70/10/20
- [x] Cho máy học, so sánh ba loại (bản đầu)
- [x] Kiểm định chéo, dò tham số, thử bỏ từng nhóm đặc trưng
- [x] Phân tích lỗi
- [x] Thử các cột để sau: tên đường, đường trước nhà, hướng nhà, hướng ban công
- [x] Trích dẫn nguồn: TiniX AI, `tinixai/vietnam-real-estates`, Hugging Face, giấy phép CC BY-NC 4.0
