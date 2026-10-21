| Bậc | Lượt hỏi | Box thô | Lọc cả ô | Sau NMS | Nháp chấm | P @0,3 [KTC] | R @0,3 [KTC] | F1 @0,3 | F1 @0,5 | Nháp trên ảnh Good | Ảnh 0 nháp | Box lọc chạm gold | mIoU mask (cặp khớp) | GP5 (dev) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A0 | 250 | 241 | 0 | 241 | 241 | 0.0166 [0.004, 0.0332] | 0.0213 [0.0048, 0.044] | 0.0186 | 0.0093 | 23 | 0 | — | 0.673 | FAIL |
| A1 | 250 | 300 | 0 | 300 | 300 | 0.07 [0.039, 0.1053] | 0.1117 [0.0618, 0.1667] | 0.0861 | 0.041 | 20 | 0 | — | 0.645 | FAIL |
| A2 | 50 | 44 | 24 | 20 | 20 | 0.45 [0.2174, 0.6667] | 0.0479 [0.019, 0.0791] | 0.0865 | 0.0481 | 1 | 30 | 6 | 0.7069 | FAIL |
| A3 | 150 | 146 | 75 | 70 | 70 | 0.2429 [0.1429, 0.3625] | 0.0904 [0.054, 0.1304] | 0.1318 | 0.1085 | 9 | 13 | 23 | 0.7062 | FAIL |
| A4 | 150 | 146 | 75 | 70 | 70 | 0.2429 [0.1429, 0.3625] | 0.0904 [0.054, 0.1304] | 0.1318 | 0.1085 | 9 | 13 | 23 | 0.6216 | FAIL |
| A5 | 150 | 146 | 82 | 63 | 63 | 0.2698 [0.15, 0.4062] | 0.0904 [0.0485, 0.133] | 0.1355 | 0.0956 | 9 | 17 | 24 | 0.7406 | FAIL |
| A6 | 150 | 146 | 75 | 70 | 70 | 0.2429 [0.1429, 0.3625] | 0.0904 [0.054, 0.1304] | 0.1318 | 0.1085 | 9 | 13 | 23 | 0.7062 | FAIL |
| A7 | 450 | 466 | 302 | 159 | 159 | 0.1321 [0.0815, 0.188] | 0.1117 [0.0705, 0.1547] | 0.121 | 0.0922 | 16 | 2 | 86 | 0.7024 | FAIL |
| A8 | 750 | 757 | 451 | 223 | 223 | 0.1435 [0.0945, 0.1959] | 0.1702 [0.1131, 0.2292] | 0.1557 | 0.1071 | 26 | 2 | 128 | 0.6795 | FAIL |
| A10 | 600 | 848 | 524 | 223 | 223 | 0.1345 [0.0736, 0.2132] | 0.1596 [0.0918, 0.2319] | 0.146 | 0.1071 | 45 | 4 | 152 | 0.7175 | FAIL |
| A9 | 256 | 214 | 107 | 101 | 101 | 0.2079 [0.1101, 0.321] | 0.1117 [0.0606, 0.1667] | 0.1453 | 0.1246 | 13 | 13 | 35 | 0.7063 | FAIL |
| G3 | 150 | 353 | 25 | 327 | 327 | 0.1896 [0.1338, 0.2457] | 0.3298 [0.2237, 0.439] | 0.2408 | 0.1631 | 14 | 4 | 14 | 0.7242 | FAIL |
| A11 | 1756 | 617 | 0 | 373 | 373 | 0.1019 [0.0611, 0.1514] | 0.2021 [0.1297, 0.2737] | 0.1355 | 0.0927 | 64 | 0 | — | 0.7104 | FAIL |
| A11_vote2 | 1756 | 617 | 0 | 111 | 111 | 0.2613 [0.1607, 0.376] | 0.1543 [0.0946, 0.2151] | 0.194 | 0.1271 | 12 | 10 | — | 0.7196 | FAIL |

Phễu (tích luỹ, cặp khớp tầng 1):

- A0: 1 tim vung (IoU 0,3) 4 → 2 box dung (IoU 0,5) 2 → 3 mask dung (mask IoU 0,5) 1 → 4 dung lop 1 · E10 có lớp @0,5 F1 0.0093
- A1: 1 tim vung (IoU 0,3) 21 → 2 box dung (IoU 0,5) 10 → 3 mask dung (mask IoU 0,5) 7 → 4 dung lop 0 · E10 có lớp @0,5 F1 0.0123
- A2: 1 tim vung (IoU 0,3) 9 → 2 box dung (IoU 0,5) 5 → 3 mask dung (mask IoU 0,5) 4 → 4 dung lop 0
- A3: 1 tim vung (IoU 0,3) 17 → 2 box dung (IoU 0,5) 14 → 3 mask dung (mask IoU 0,5) 13 → 4 dung lop 0
- A4: 1 tim vung (IoU 0,3) 17 → 2 box dung (IoU 0,5) 14 → 3 mask dung (mask IoU 0,5) 11 → 4 dung lop 0
- A5: 1 tim vung (IoU 0,3) 17 → 2 box dung (IoU 0,5) 12 → 3 mask dung (mask IoU 0,5) 12 → 4 dung lop 0
- A6: 1 tim vung (IoU 0,3) 17 → 2 box dung (IoU 0,5) 14 → 3 mask dung (mask IoU 0,5) 13 → 4 dung lop 0
- A7: 1 tim vung (IoU 0,3) 21 → 2 box dung (IoU 0,5) 16 → 3 mask dung (mask IoU 0,5) 14 → 4 dung lop 0
- A8: 1 tim vung (IoU 0,3) 32 → 2 box dung (IoU 0,5) 22 → 3 mask dung (mask IoU 0,5) 19 → 4 dung lop 0
- A10: 1 tim vung (IoU 0,3) 30 → 2 box dung (IoU 0,5) 22 → 3 mask dung (mask IoU 0,5) 20 → 4 dung lop 0
- A9: 1 tim vung (IoU 0,3) 21 → 2 box dung (IoU 0,5) 18 → 3 mask dung (mask IoU 0,5) 17 → 4 dung lop 0
- G3: 1 tim vung (IoU 0,3) 62 → 2 box dung (IoU 0,5) 42 → 3 mask dung (mask IoU 0,5) 36 → 4 dung lop 0
- A11: 1 tim vung (IoU 0,3) 38 → 2 box dung (IoU 0,5) 26 → 3 mask dung (mask IoU 0,5) 23 → 4 dung lop 0
- A11_vote2: 1 tim vung (IoU 0,3) 29 → 2 box dung (IoU 0,5) 19 → 3 mask dung (mask IoU 0,5) 18 → 4 dung lop 0

Recall theo lớp gold @0,3 (không xét lớp nháp):

- A0: crushed 0/73 · deposit 2/12 · long_scratch 0/56 · other 1/8 · spaced_strand 0/36 · welded_strand 1/3
- A1: crushed 8/73 · deposit 2/12 · long_scratch 7/56 · other 1/8 · spaced_strand 0/36 · welded_strand 3/3
- A2: crushed 5/73 · deposit 1/12 · long_scratch 2/56 · other 0/8 · spaced_strand 0/36 · welded_strand 1/3
- A3: crushed 9/73 · deposit 1/12 · long_scratch 6/56 · other 1/8 · spaced_strand 0/36 · welded_strand 0/3
- A4: crushed 9/73 · deposit 1/12 · long_scratch 6/56 · other 1/8 · spaced_strand 0/36 · welded_strand 0/3
- A5: crushed 8/73 · deposit 1/12 · long_scratch 7/56 · other 1/8 · spaced_strand 0/36 · welded_strand 0/3
- A6: crushed 9/73 · deposit 1/12 · long_scratch 6/56 · other 1/8 · spaced_strand 0/36 · welded_strand 0/3
- A7: crushed 12/73 · deposit 1/12 · long_scratch 7/56 · other 1/8 · spaced_strand 0/36 · welded_strand 0/3
- A8: crushed 17/73 · deposit 1/12 · long_scratch 12/56 · other 1/8 · spaced_strand 0/36 · welded_strand 1/3
- A10: crushed 16/73 · deposit 1/12 · long_scratch 11/56 · other 1/8 · spaced_strand 0/36 · welded_strand 1/3
- A9: crushed 12/73 · deposit 1/12 · long_scratch 7/56 · other 1/8 · spaced_strand 0/36 · welded_strand 0/3
- G3: crushed 31/73 · deposit 3/12 · long_scratch 23/56 · other 2/8 · spaced_strand 2/36 · welded_strand 1/3
- A11: crushed 21/73 · deposit 1/12 · long_scratch 14/56 · other 1/8 · spaced_strand 0/36 · welded_strand 1/3
- A11_vote2: crushed 15/73 · deposit 1/12 · long_scratch 11/56 · other 1/8 · spaced_strand 0/36 · welded_strand 1/3
