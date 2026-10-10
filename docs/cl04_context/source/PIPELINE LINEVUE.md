> **Bản chép** từ `D:\Auto_Label\docs\consultation\LineVue\PIPELINE LINEVUE.md` @ CAL commit `8fc60d7` (2026-10-10). Liên kết nội bộ (`exp_data/…`, `CLAIM_REGISTER.md`, mã CLM / FID) tra theo [CAL_REFERENCES.md](../../cl02_normative_references/CAL_REFERENCES.md). **Không sửa nội dung bản chép**; bản gốc ở CAL.

BÁO CÁO PHÂN TÍCH QUY TRÌNH LABELING – SO SÁNH AUTO‑LABEL HIỆN NAY & PIPELINE LINEVUE
🧩 I. Tổng quan hai mô hình
1. Auto‑Label truyền thống (Hydro)
Dùng mô hình detection chuyên ngành (RF‑DETR).

Dùng mô hình segmentation chuyên ngành (Mask2Former).

Có fusion logic L3.

Có QA nhiều tầng (L4, L5).

Có synthetic để mở rộng domain.

Pooling dữ liệu nhiều khách hàng.

Taxonomy cố định (7 lớp).

Mục tiêu: tạo nhãn chính xác cho domain Hydro.

2. Pipeline mới LineVue (James)
Dùng VLM (Qwen local, GPT nếu public).

Dùng SAM 3 để segment.

Không fusion, không synthetic.

Không pooling dữ liệu khách hàng.

Mỗi khách hàng có taxonomy riêng.

Chạy Cold Start → Stage 1 → Stage 2.

Mục tiêu: tạo nhãn nhanh cho nhiều khách hàng khác nhau, không phụ thuộc domain.

🧮 II. Bảng so sánh chi tiết
Thành phần	Auto‑Label Hydro	Pipeline LineVue
Detection	RF‑DETR (train theo domain)	VLM (Qwen/GPT)
Segmentation	Mask2Former	SAM 3
Fusion	Có L3 fusion	Không có
Synthetic	Có (FID‑601, FID‑611)	Không dùng
QA	L4, L5 nhiều tầng	QA trong CVAT
Taxonomy	Cố định 7 lớp	Mỗi khách hàng tự định nghĩa
Pooling dữ liệu	Có	Không
Cold Start	Không có bước kiểm tra lớp mới	Có Slide 1: kiểm tra lớp mới bằng gold set
Stage 1	Auto‑label + fusion	Auto‑label thô (VLM + SAM 3 + người sửa)
Stage 2	Auto‑label hoàn chỉnh	Pre‑label model + retrain
Gold set	S1 table	Gold set riêng từng khách
Mục tiêu	Độ chính xác cao cho domain Hydro	Tốc độ, đa khách hàng, không pooling


🔁 III. Sơ đồ pipeline từ đầu vào → đầu ra (có vòng lặp)
1. Cold Start (Slide 1)
Code
Định nghĩa lớp → Tạo gold set → VLM detect → SAM 3 mask → Score → 
    ├── YES → dùng auto‑label thô
    └── NO → người label từ đầu
Mục tiêu: kiểm tra xem lớp mới có khả thi với VLM + SAM 3 hay không.

2. Stage 1 – Auto‑Label thô (Slide 2.1)
Code
Batch ảnh khách hàng →
VLM detect →
SAM 3 mask →
Người sửa + gán class →
Lưu nhãn →
Đủ 1–2k ảnh? →
    ├── NO → quay lại vòng lặp Stage 1
    └── YES → sang Stage 2
Mục tiêu: tạo dataset sạch đủ lớn để train mô hình pre‑label.

3. Stage 2 – Auto‑Label hoàn chỉnh (Slide 2.2)
Code
Train mô hình pre‑label →
Model detect →
SAM 3 mask →
Người sửa →
Lưu nhãn →
Retrain →
Lặp lại Stage 2
Mục tiêu: mô hình pre‑label ngày càng tốt hơn, giảm công sức người.

🧠 IV. Phân tích hiểu biết sâu về quy trình LineVue
1. Vì sao phải có Slide 1 (Cold Start)?
Kiểm tra xem lớp mới có khả thi với VLM + SAM 3.

Tránh việc chạy auto‑label trên lớp mà VLM không nhận ra.

Tạo gold set chuẩn để score mọi mô hình sau này.

Đây là checkpoint chất lượng trước khi vào sản xuất.

2. Vì sao Stage 1 vẫn dùng lại VLM + SAM 3?
Slide 1 chỉ test trên gold set nhỏ (<50 ảnh).

Stage 1 phải chạy trên hàng trăm – hàng ngàn ảnh thật.

VLM + SAM 3 là công cụ auto‑label thô trước khi có mô hình pre‑label.

3. Vì sao Stage 1 không có mô hình detection riêng?
Vì chưa có dataset để train.

Stage 1 chính là nơi tạo dataset sạch.

4. Vì sao Stage 2 mới có mô hình pre‑label?
Vì cần 1–2k ảnh verified để train.

Mô hình pre‑label sẽ thay thế VLM trong detection.

Giảm chi phí GPT/Qwen.

Tăng tốc độ và độ chính xác.

5. Vì sao không pooling dữ liệu khách hàng?
Chính sách bảo mật: dữ liệu khách hàng không được chia sẻ.

Mỗi khách hàng có mô hình riêng.

Không có mô hình tổng như Hydro.

6. Vai trò của SAM 3 trong toàn pipeline
Segment zero‑shot từ box/point.

Tạo OBB.

Không cần train.

Phù hợp cold start và multi‑client.

7. Vai trò của gold set
Là S1 table phiên bản nhỏ.

Dùng để score mọi mô hình.

Không bao giờ dùng để train.

Mỗi khách hàng có gold set riêng.

📝 V. Kết luận
Pipeline LineVue không phải bản sao của auto‑label Hydro.
Nó là phiên bản đơn giản hóa, tối ưu cho:

nhiều khách hàng

không pooling

không synthetic

không fusion

không domain cố định

cold start nhanh

chi phí thấp

tốc độ triển khai cao

Điểm khác biệt lớn nhất:

Hydro = mô hình chuyên ngành + synthetic + fusion + pooling.
LineVue = VLM + SAM 3 + gold set + pre‑label model riêng từng khách.