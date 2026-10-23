| Vai trò (v4) | Ảnh | anomaly / good (nhãn khách) | Lượt quay | Đơn vị vật lý |
|---|---|---|---|---|
| excluded:temporal_buffer | 1 | 0 / 1 | 1 | 1 |
| gold_dev (⊂ train_dev) | 50 | 25 / 25 | 14 | 45 |
| hold | 424 | 265 / 159 | 15 | 122 |
| test | 226 | 120 / 106 | 1 | 83 |
| train_dev | 246 | 132 / 114 | 13 | 101 |
| train_fit | 1283 | 697 / 586 | 17 | 486 |

gold_andy v1: 50 ảnh (5 Andy gắn Good) · 188 box trên 45 ảnh · theo lớp {'crushed': 73, 'long_scratch': 56, 'spaced_strand': 36, 'deposit': 12, 'other': 8, 'welded_strand': 3} · theo nguồn ứng viên {'Andy tự vẽ': 2, 'chỉ GPT (S1/S2)': 56, 'chỉ bản đồ (S3–S5)': 126, 'GPT + bản đồ': 4}

| Nguồn đề xuất của mục audit | Mục | → vết thêm (loi_chua_ghi) |
|---|---|---|
| Qwen A11_vote2 | 58 | 39 |
| bản đồ top 3 | 24 | 2 |
| ngẫu nhiên | 20 | 3 |
| GPT S2 | 9 | 8 |
| GPT S2 + Qwen A11_vote2 | 7 | 5 |
| Qwen A11_vote2 + bản đồ top 3 | 5 | 1 |
| GPT S2 + Qwen A11_vote2 + bản đồ top 3 | 1 | 1 |
