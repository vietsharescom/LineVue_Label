# LVL-REF-001 — Qwen3-VL: model card, licence, cỡ chạy được trên RTX 2060 6 GB
ID: LVL-REF-001 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Nguồn: model card Hugging Face Qwen/Qwen3-VL-2B / 4B / 8B-Instruct + README GitHub QwenLM/Qwen3-VL (đọc 2026-10-11) | Độ tin cậy: V1 nguồn gốc (trừ ước tính VRAM: V3) | Thẻ: VLM, Qwen, licence, GPU

<!-- CT-002 (Jira LVL-13), SRS-G0-109. Không sửa CAL-PLN-008 (ở CAL, L3) — đề xuất ở mục 2 để Andy mang sang cửa sổ CAL. -->

## 1. Tóm tắt (điều cần nhớ)
- **Licence: Apache-2.0** cho 2B, 4B, 8B-Instruct (model card, V1) và repo (README, V1) → dùng / giao được, ghi licence theo SRS-NFR-004.
- **Họ Qwen3-VL** (README, V1): 235B-A22B (23/09/2025) · 30B-A3B (04/10/2025) · **4B, 8B** (15/10/2025) · **2B**, 32B (21/10/2025); mỗi cỡ có bản Instruct và Thinking; có bản FP8 (cần NVIDIA H100+, CUDA 12+).
- **Yêu cầu phần mềm** (README, V1): `transformers >= 4.57.0`; vLLM `>= 0.11.0`; `qwen-vl-utils==0.0.14`. Máy này (V0, 2026-10-11): transformers **5.14.1** ✓ · torch 2.13.0+cu130 · bitsandbytes 0.50.2 · qwen-vl-utils **chưa cài**.
- **Box / grounding** (README, V1): *"Using relative position coordinates, it supports both boxes and points"* — **toạ độ tương đối**, README **không nói thang** (0–1000 hay 0–1). Khác Qwen2.5-VL (CAL đã chấm theo cách cũ) → phải kiểm thang trên vài khung TRAIN trước khi chấm, nếu không box sai hết.
- **Chạy trên RTX 2060 6 GB (ước tính, V3 — số học, chưa đo):** trọng số BF16 ≈ 2 byte / tham số → 2B ≈ 4 GB (vừa sát), 4B ≈ 8 GB (**không vừa**), 8B (model card ghi "9B params") ≈ 18 GB (không vừa). Nén 4-bit (bitsandbytes) ≈ 0,5–0,7 byte / tham số → 4B ≈ 2,5–3 GB (vừa), 8B ≈ 5–6 GB (sát giới hạn, chưa kể ảnh). RTX 2060 (Turing) **không có BF16 phần cứng và không chạy FlashAttention-2** (README: FA2 chỉ cho fp16 / bf16; FA2 cần GPU Ampere trở lên — V2) → chạy fp16 / 4-bit, attention thường, chậm hơn.

## 2. Dùng cho (SRS / FID / EXP / quyết định nào)
- **SRS-G0-109** ("Làn VLM tại chỗ SHALL được đo — Qwen3-VL 4B / 8B, cùng luật chấm CAL"). Đề xuất kế hoạch đo (cần Andy duyệt, rồi mở `experiments/LVL-EXP-001_…`):
  | Làn | Model | Chạy ở | Lý do |
  |---|---|---|---|
  | Tại chỗ A | Qwen3-VL-**2B**-Instruct fp16 | RTX 2060 | vừa 6 GB không nén; mốc nhỏ nhất |
  | Tại chỗ B | Qwen3-VL-**4B**-Instruct 4-bit | RTX 2060 | đúng cỡ SRS-G0-109 nêu; phải nén mới vừa |
  | Colab | Qwen3-VL-**8B**-Instruct BF16 | Colab GPU | Hydro công khai → được dùng Colab (SRS-G0-107, AIMS L3) |
  Đối chứng: Qwen2.5-VL-3B đã đo 22,4 % (CLM-267, CAL-EXP-054) — cùng dữ liệu, cùng luật chấm.
- **Đề xuất sửa CAL-PLN-008** (tệp ở CAL, **chưa commit, chưa duyệt** — Andy làm ở cửa sổ CAL, PA-005):
  1. §2 model #1: Qwen2.5-VL-7B → **Qwen3-VL-8B-Instruct** (cùng licence Apache-2.0, mới hơn); giữ Qwen2.5-VL-7B làm đối chứng nếu cần.
  2. §3: thêm bước **kiểm thang toạ độ tương đối** của Qwen3-VL trên 10–20 khung TRAIN trước khi chấm.
  3. §3 / phần mềm: `transformers >= 4.57.0`, `qwen-vl-utils==0.0.14`.
  4. Thêm làn tại chỗ 2B fp16 / 4B 4-bit (bảng trên) — đúng slide 3 việc 2 "VLM mở họ Qwen chạy tại chỗ".
- Không cần FID (đây là phép đo → LVL-EXP, AIMS §13.1 E2).

## 3. Nội dung (trích nguồn)
| Nguồn | Trích |
|---|---|
| [Qwen/Qwen3-VL-4B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct) | "License: apache-2.0"; "4B params", BF16; "provides stronger 2D grounding and enables 3D grounding"; khuyên cài transformers từ source (4.57.0 lúc viết chưa phát hành); FA2 cho tốc độ + tiết kiệm bộ nhớ. Không ghi VRAM. |
| [Qwen/Qwen3-VL-8B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct) | "License: apache-2.0"; "9B params", BF16; có mục "Browse Quantizations" (116 bản nén cộng đồng). Không ghi VRAM. |
| [Qwen/Qwen3-VL-2B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct) | "License: apache-2.0"; "2B params", BF16. |
| [QwenLM/Qwen3-VL (GitHub)](https://github.com/QwenLM/Qwen3-VL) | ngày phát hành từng cỡ (mục 1); "Using relative position coordinates, it supports both boxes and points"; "The Qwen3-VL model requires transformers >= 4.57.0"; "vllm>=0.11.0"; FP8 "Requires NVIDIA H100+ and CUDA 12+"; "FlashAttention-2 can only be used when a model is loaded in torch.float16 or torch.bfloat16"; repo Apache-2.0. |
Nguồn thứ cấp đã xem nhưng **không dùng làm căn cứ**: NVIDIA NeMo AutoModel docs, llm-stats.com, Roboflow playground (số context 256K / 262.144 mâu thuẫn nhau).
