# EXP-053 — tổng kết đúng / sai theo lớp (GT3 v1.3, 24 ảnh · 254 vết · ghép tâm · số V0)

**Tìm vết:** đúng = vết được ≥ 1 nháp chạm · sót = không nháp nào chạm. **Gọi tên:** trên box Andy (oracle-box), ảnh mẫu A-mới 112 ảnh.

| Lớp | Vết | N1-P0 đúng / sót | N1-P1 đúng / sót | N2 đúng / sót | N3 đúng / sót | Tên kNN đúng / sai | Tên logistic đúng / sai | Hay nhầm thành (logistic) |
|---|---|---|---|---|---|---|---|---|
| crushed | 66 | 16 / 50 | 16 / 50 | 16 / 50 | 22 / 44 | 37 / 29 | 30 / 36 | deposit 9, mold 8, other 8 |
| long_scratch | 44 | 12 / 32 | 16 / 28 | 7 / 37 | 19 / 25 | 14 / 30 | 15 / 29 | crushed 17, mold 6, welded_strand 3 |
| mold | 82 | 1 / 81 | 1 / 81 | 1 / 81 | 1 / 81 | 34 / 48 | 44 / 38 | deposit 14, crushed 7, welded_strand 7 |
| deposit | 46 | 0 / 46 | 2 / 44 | 3 / 43 | 5 / 41 | 16 / 30 | 26 / 20 | long_scratch 7, mold 5, crushed 4 |
| discoloration | 4 | 2 / 2 | 3 / 1 | 3 / 1 | 4 / 0 | 2 / 2 | 3 / 1 | shadow 1 |
| welded_strand | 3 | 2 / 1 | 2 / 1 | 2 / 1 | 2 / 1 | 0 / 3 | 3 / 0 | — |
| other | 9 | 5 / 4 | 5 / 4 | 3 / 6 | 5 / 4 | 0 / 9 | 1 / 8 | crushed 3, welded_strand 3, mold 2 |
| **Tổng** | **254** | **38 / 216** | **45 / 209** | **35 / 219** | **58 / 196** | **103 / 151** | **122 / 132** | |

| Nguồn | Nháp | Báo nhầm (không chạm vết nào) | trong đó trên bóng |
|---|---|---|---|
| N1-P0 | 43 | 0 | 0 |
| N1-P1 | 51 | 0 | 0 |
| N2 | 66 | 20 | 5 |
| N3 | 100 | 20 | 5 |
