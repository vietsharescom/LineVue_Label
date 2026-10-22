"""LVL-RPT-022 v0.4 — NỘI DUNG DUY NHẤT của bộ họp tuần 21/10 (AIMS_MANUAL §15, Andy #1357): deck VI + EN (A), Word kịch bản EN (B),
báo cáo tiến độ gửi James EN (C) đều đọc từ đây — sửa một chỗ, dựng lại cả bộ (N2).
Phạm vi: CHỈ thí nghiệm GPT (EXP-037 / 038 + phần GPT của EXP-041); kế hoạch LineVue chỉ nêu ngắn, chi tiết tuần sau.
Riêng tư (§15.5d): không mã việc nội bộ, không ghi chú riêng / tư vấn, không đường dẫn máy — chỉ mã EXP + số.
Mọi số V0: EXP-037 README §4.2 / §4.3 (dòng 136 / 151–161 / 165–166) · EXP-038 README §4 (dòng 84–110, 119–127, 139) +
results/score_gold_v1.json · EXP-041 results/ladder.md (A3, G3) + results/screen.md (F0, S2 + vùng nóng) · gold v1 annotations.json
(provenance 126 / 60 / 2)."""

S = []   # mỗi slide: dict; chữ theo ngôn ngữ {"en": …, "vi": …}

S.append(dict(
    kind="cover",
    title={"en": "LineVue: what GPT can and cannot do for defect labelling",
           "vi": "LineVue: GPT làm được gì và chưa được gì cho gán nhãn lỗi"},
    sub={"en": "Weekly project meeting · GPT experiments (EXP-037 / 038 / 041)",
         "vi": "Họp dự án hằng tuần · thí nghiệm GPT (EXP-037 / 038 / 041)"},
    by={"en": "Andy Phan · Maple Leaf Group · 21 Oct 2026", "vi": "Andy Phan · Maple Leaf Group · 21/10/2026"},
    say={"en": "Today I focus only on the GPT experiments: what GPT does well, where it fails, and what that means for LineVue. "
               "The LineVue pipeline itself will be presented in detail next week.",
         "vi": "Hôm nay tôi chỉ tập trung vào các thí nghiệm GPT: GPT làm tốt gì, hỏng ở đâu và điều đó có nghĩa gì cho LineVue. "
               "Pipeline LineVue sẽ trình bày chi tiết tuần sau."}))

S.append(dict(
    kind="takeaways",
    title={"en": "Three takeaways", "vi": "Ba ý chính"},
    cards=[("GPT", {"en": ("GPT finds where a defect is — not what it is",
                           "Open question + box: best locator measured (Hydro F1 0.69 · LineVue F1 0.44, precision 0.77). Class names are unreliable."),
                    "vi": ("GPT tìm được vết ở đâu — chưa nói được là lỗi gì",
                           "Hỏi mở + box: nguồn tìm vị trí tốt nhất đã đo (Hydro F1 0,69 · LineVue F1 0,44, precision 0,77). Tên lớp chưa tin được.")}),
           ("QWEN", {"en": ("Show GPT the cable, not the scene",
                            "Cable strip zoomed ×2 doubles the defects found (29 → 58) at the same precision. Small tiles hurt (precision 0.19)."),
                     "vi": ("Đưa GPT xem dải cáp, không phải cả cảnh",
                            "Dải cáp phóng ×2 tìm gấp đôi vết (29 → 58), precision giữ nguyên. Cắt ô nhỏ thì hại (precision 0,19).")}),
           ("HEAT", {"en": ("GPT alone is not enough",
                            "It misses 130 of 188 defects — small, faint marks and strand gaps; no prompt or crop has fixed that so far."),
                     "vi": ("Chỉ GPT là chưa đủ",
                            "GPT sót 130 / 188 vết — vết nhỏ, mờ và khe hở sợi; đến nay chưa prompt hay cách cắt nào khắc phục được.")})],
    key={"en": "GPT is a good location drafter; we still need a second source and our own trained model.",
         "vi": "GPT là nguồn nháp vị trí tốt; vẫn cần nguồn thứ hai và model riêng được train."},
    say={"en": "If you remember three things. One: GPT is good at finding where a defect is, not at naming it. Two: how we show the "
               "image matters — a zoomed cable strip doubles what GPT finds. Three: GPT alone still misses about two thirds of the "
               "defects, so we need a second source and, in the end, our own model.",
         "vi": "Nếu nhớ ba điều. Một: GPT giỏi tìm vết ở đâu, không giỏi gọi tên. Hai: cách đưa ảnh rất quan trọng — dải cáp phóng to "
               "giúp GPT tìm gấp đôi. Ba: chỉ GPT vẫn sót khoảng hai phần ba số vết, nên cần nguồn thứ hai và cuối cùng là model riêng."}))

S.append(dict(
    kind="chart",
    title={"en": "1 · Point with a box, not a dot", "vi": "1 · Chỉ vết bằng box, không bằng điểm"},
    sub={"en": "Hydro: 20 images with expert labels · the same SAM 3 draws every mask",
         "vi": "Hydro: 20 ảnh có nhãn chuyên gia · cùng một SAM 3 vẽ mọi mask"},
    chart=dict(cats={"en": ["GPT open · box", "GPT open · point", "GPT per-class · box", "GPT per-class + definitions",
                            "Qwen 4B per-class · box"],
                     "vi": ["GPT hỏi mở · box", "GPT hỏi mở · điểm", "GPT từng lớp · box", "GPT từng lớp + định nghĩa",
                            "Qwen 4B từng lớp · box"]},
               series=[("F1", (0.69, 0.32, 0.20, 0.20, 0.08))],
               ctitle={"en": "Box F1 @ IoU 0.3 (Hydro, 20 images)", "vi": "Box F1 @ IoU 0,3 (Hydro, 20 ảnh)"},
               colors=["GPT"], per_point=["GPT", "GPT", "GPT", "GPT", "QWEN"], maxv=1.0, horizontal=True),
    stats=[("0.425", {"en": "SAM 3 mask from a GPT box (mIoU)", "vi": "Mask SAM 3 từ box GPT (mIoU)"}, "GPT"),
           ("0.483", {"en": "from an expert box — reference", "vi": "từ box chuyên gia — mốc tham chiếu"}, "INK"),
           ("0.137", {"en": "from a GPT point — paints the whole strand", "vi": "từ điểm GPT — tô cả sợi cáp"}, "INK")],
    bullets={"en": [("Open question + box: ", "F1 0.69, precision 0.92 — asked one class at a time only 0.20."),
                    ("Box → SAM 3: ", "mask 0.425, close to 0.483 from an expert box; a point gives 0.137."),
                    ("Caveat: ", "20 images, 8 defects with masks, no CI; Qwen was only asked per class.")],
             "vi": [("Hỏi mở + box: ", "F1 0,69, precision 0,92 — hỏi từng lớp chỉ 0,20."),
                    ("Box → SAM 3: ", "mask 0,425, gần 0,483 của box chuyên gia; điểm chỉ 0,137."),
                    ("Hạn chế: ", "20 ảnh, 8 vết có mask, không KTC; Qwen chỉ được hỏi từng lớp.")]},
    key={"en": "Ask GPT an open question and ask for boxes — never single points.",
         "vi": "Hỏi GPT câu hỏi mở và yêu cầu box — không dùng điểm."},
    source={"en": "Source: EXP-037 §4.2 · Hydro DEV20 (20 images, 20 expert defects) · 750 GPT calls, ~5 USD",
            "vi": "Nguồn: EXP-037 §4.2 · Hydro DEV20 (20 ảnh, 20 lỗi chuyên gia) · 750 lượt GPT, ~5 USD"},
    say={"en": "First finding: how to ask GPT and how it should mark a defect. On 20 Hydro images with expert labels, an open "
               "question with a box gives F1 0.69 with precision 0.92. Asking one class at a time drops F1 to 0.20, and adding expert "
               "definitions does not help. On the right: SAM 3 turns a GPT box into a mask almost as good as from an expert box — 0.425 "
               "versus 0.483 — while a single point gives only 0.137. So: open question, boxes.",
         "vi": "Phát hiện thứ nhất: hỏi GPT thế nào và GPT nên đánh dấu vết ra sao. Trên 20 ảnh Hydro có nhãn chuyên gia, hỏi mở bằng box "
               "đạt F1 0,69, precision 0,92. Hỏi từng lớp chỉ còn 0,20, thêm định nghĩa chuyên gia không giúp. Bên phải: SAM 3 biến box GPT "
               "thành mask gần bằng box chuyên gia — 0,425 so với 0,483 — còn một điểm chỉ 0,137. Vậy: hỏi mở, dùng box."}))

S.append(dict(
    kind="image", img="w_gpt_vs_qwen_{lang}.jpg",
    title={"en": "LineVue: a GPT box hits, a point floods the cable",
           "vi": "Trên LineVue: box GPT trúng vết, điểm GPT tô cả sợi cáp"},
    sub={"en": "Same images · yellow = model output · purple = SAM 3 mask",
         "vi": "Cùng ảnh · vàng = chỗ model chỉ · tím = mask SAM 3"},
    key={"en": "A box keeps SAM 3 on the defect; one dot on identical strands makes it paint the whole cable.",
         "vi": "Box giữ SAM 3 trong vết; một điểm trên các sợi giống hệt khiến SAM 3 tô cả sợi cáp."},
    source={"en": "Figure: EXP-037 figs/l50_gpt_vs_qwen.jpg (rows 1, 3)", "vi": "Hình: EXP-037 figs/l50_gpt_vs_qwen.jpg (hàng 1, 3)"},
    say={"en": "A LineVue example. Left, Qwen boxes bolts or the whole cable. Middle, GPT with a box hits the small mark on the strand "
               "and the mask stays inside. Right, GPT with a point: SAM 3 paints the whole cable, because one dot on identical twisted "
               "strands does not say where the defect starts or ends.",
         "vi": "Ví dụ LineVue. Trái, Qwen khoanh bu-lông hoặc cả sợi cáp. Giữa, GPT bằng box trúng vết nhỏ trên sợi, mask nằm gọn trong. "
               "Phải, GPT bằng điểm: SAM 3 tô cả sợi cáp, vì một điểm trên các sợi xoắn giống hệt không cho biết vết bắt đầu và kết thúc ở đâu."}))

S.append(dict(
    kind="tiles",
    title={"en": "2 · GPT finds where — but cannot name the class", "vi": "2 · GPT tìm được chỗ — nhưng chưa gọi đúng lớp"},
    sub={"en": "Asked class by class, GPT says \"yes\" too often (Hydro) · open question repeated twice (LineVue)",
         "vi": "Hỏi từng lớp, GPT nói \"có\" quá nhiều (Hydro) · hỏi mở lặp 2 lần (LineVue)"},
    tiles=[("61 / 121", {"en": "calls about a class NOT in the image still returned a region",
                         "vi": "lượt hỏi một lớp KHÔNG có trong ảnh vẫn trả vùng"}, "GPT"),
           ("19 / 52", {"en": "regions given two or more classes", "vi": "vùng bị gán từ 2 lớp trở lên"}, "GPT"),
           ("0.20", {"en": "F1 per class — expert definitions don't help", "vi": "F1 hỏi từng lớp — thêm định nghĩa vẫn vậy"}, "GPT"),
           ("46 / 50", {"en": "open question asked twice: same defect / no-defect call", "vi": "hỏi mở 2 lần: cùng kết luận có / không lỗi"},
            "INK")],
    bullets={"en": [("False agreement: ", "asked \"is there a deposit?\", GPT often boxes something and calls it a deposit."),
                    ("Location is stable: ", "two identical runs agree on 46 / 50 images (box IoU 0.80) — but names overlap only 46 %."),
                    ("Not proven: ", "that GPT can never classify — only zero-shot prompts were tried, no example images.")],
             "vi": [("Đồng ý giả: ", "hỏi \"có deposit không?\", GPT hay khoanh một chỗ rồi gọi là deposit."),
                    ("Vị trí ổn định: ", "hai lượt giống hệt cùng kết luận 46 / 50 ảnh (IoU box 0,80) — nhưng tên chỉ trùng 46 %."),
                    ("Chưa chứng minh: ", "GPT không bao giờ phân lớp được — mới thử prompt zero-shot, chưa có ảnh mẫu.")]},
    key={"en": "Use GPT for where the defect is; the class comes from a person or a trained model.",
         "vi": "Dùng GPT để biết vết ở đâu; lớp do người hoặc model đã train quyết định."},
    source={"en": "Source: EXP-037 §4.2–4.3 (Hydro per-class calls; LineVue 50 images, open question run twice)",
            "vi": "Nguồn: EXP-037 §4.2–4.3 (Hydro hỏi từng lớp; LineVue 50 ảnh, hỏi mở chạy 2 lần)"},
    say={"en": "Second finding: GPT finds where, not what. When we ask one fixed class — \"is there a deposit?\" — GPT tends to say yes. "
               "In 61 of 121 calls about a class that was not in the image, it still drew a region, and 19 of 52 regions got two or more "
               "classes. Expert definitions did not fix it. When we ask the open question twice, the location is stable — 46 of 50 "
               "images get the same call — but the names change. So GPT gives the location; the class comes later.",
         "vi": "Phát hiện thứ hai: GPT tìm được chỗ, không gọi được tên. Khi hỏi một lớp cố định — \"có deposit không?\" — GPT hay nói có. "
               "61 / 121 lượt hỏi lớp không có trong ảnh vẫn khoanh vùng, 19 / 52 vùng bị gán từ 2 lớp. Định nghĩa chuyên gia không sửa được. "
               "Hỏi mở hai lần thì vị trí ổn định — 46 / 50 ảnh cùng kết luận — nhưng tên thay đổi. Vậy GPT cho vị trí, lớp gán sau."}))

S.append(dict(
    kind="image", img="w_per_class_{lang}.jpg",
    title={"en": "One region, many classes when asked per class", "vi": "Một vùng, nhiều lớp khi hỏi từng lớp"},
    sub={"en": "Hydro · green = expert box · red = GPT · purple = SAM 3 mask · the question is under each column",
         "vi": "Hydro · xanh lá = box chuyên gia · đỏ = GPT · tím = mask SAM 3 · câu hỏi ghi dưới từng cột"},
    key={"en": "GPT boxes the right spot in every column — only the class answers go wrong.",
         "vi": "GPT khoanh đúng chỗ ở mọi cột — chỉ câu trả lời về lớp là sai."},
    source={"en": "Figure: EXP-037 figs/h20_examples.jpg (rows 2, 4)", "vi": "Hình: EXP-037 figs/h20_examples.jpg (hàng 2, 4)"},
    say={"en": "Each row is one image, asked three ways. Top row: the expert marked a welded strand. GPT boxes that spot in all three "
               "columns. Asked openly it says \"strand damage\"; asked class by class it says yes to broken strand, crushed, deposit and "
               "welded strand — only welded strand is right. Bottom row, a long scratch: per class, GPT gives it five classes.",
         "vi": "Mỗi hàng là một ảnh, hỏi ba cách. Hàng trên: chuyên gia đánh dấu welded strand. GPT khoanh đúng chỗ ở cả ba cột. Hỏi mở "
               "thì nói \"strand damage\"; hỏi từng lớp thì nói có với broken strand, crushed, deposit và welded strand — chỉ welded strand "
               "đúng. Hàng dưới, vết xước dài: hỏi từng lớp, GPT gán năm lớp."}))

# v0.18 (Andy #1388): ảnh chụp notebook Phần B chạy lại trên Colab 22/10 — minh hoạ finding 1 + 2 trên MỘT ảnh LineVue (không số đo mới;
# số box / điểm đọc từ hình; "3 box, trúng 3" = EXP-038 results/per_image_l1_l2.json G012 l1_box / l1_hit, gold 5)
S.append(dict(
    kind="image", img="w_colab_g012_{lang}.jpg",
    title={"en": "Re-run in Colab: six ways to ask GPT on one LineVue image",
           "vi": "Chạy lại trên Colab: sáu cách hỏi GPT trên một ảnh LineVue"},
    sub={"en": "Notebook demo (Part B), full frame, SAM 3 on · first 4 panels = box, last 3 = point · class name next to each mark",
         "vi": "Demo notebook (Phần B), cả khung, bật SAM 3 · 4 ô đầu = box, 3 ô cuối = điểm · tên lớp cạnh mỗi dấu"},
    key={"en": "Only the open question with boxes gives a clean draft — the same picture as findings 1 and 2.",
         "vi": "Chỉ hỏi mở + box cho bản nháp sạch — đúng như phát hiện 1 và 2."},
    source={"en": "Figure: notebook Part B run on 22 Oct 2026, gold image G012 (answer key: 5 defects) · one image, one run — "
                  "illustration only, not a new measurement · EXP-038 scored this image: 3 boxes, 3 hits",
            "vi": "Hình: notebook Phần B chạy 22/10/2026, ảnh gold G012 (đáp án: 5 vết) · một ảnh, một lần chạy — "
                  "chỉ minh hoạ, không phải số đo mới · EXP-038 chấm ảnh này: 3 box, trúng 3"},
    say={"en": "Before sending this, we re-ran the notebook demo in Colab on one LineVue image and asked GPT all six ways at once. "
               "With boxes, the open question gives three small boxes on the marks, and SAM 3 keeps the masks inside them — the "
               "scored experiment found the same three hits on this image. Asked class by class, GPT returns seven and nine boxes, some "
               "as long as the cable, and stacks two or three class names on the same spot. With points, from one dot SAM 3 paints "
               "the whole cable. It looks messy on purpose — it is the same lesson: open question, boxes.",
         "vi": "Trước khi gửi, chúng tôi chạy lại demo notebook trên Colab với một ảnh LineVue và hỏi GPT cả sáu cách một lúc. Với box: "
               "hỏi mở cho ba box nhỏ đúng vết, mask SAM 3 nằm gọn trong — thí nghiệm đã chấm cũng trúng đúng ba vết này. Hỏi từng "
               "lớp, GPT trả bảy và chín box, có box dài hết cáp, và xếp hai ba tên lớp lên cùng một chỗ. Với điểm: từ một điểm "
               "SAM 3 tô cả sợi cáp. Hình trông lộn xộn là có chủ ý — cùng một bài học: hỏi mở, dùng box."}))

S.append(dict(
    kind="chart",
    title={"en": "3 · Crop the cable strip and zoom ×2", "vi": "3 · Cắt dải cáp và phóng ×2"},
    sub={"en": "LineVue gold v1: 50 images, 188 defects, verified in 2 CVAT rounds · defect-level F1 @ IoU 0.3",
         "vi": "Gold LineVue v1: 50 ảnh, 188 vết, xác minh qua 2 vòng CVAT · F1 mức vết @ IoU 0,3"},
    chart=dict(cats={"en": ["GPT cable strip ×2 · box", "GPT full frame · box", "Qwen 4B full frame*", "GPT full frame · point"],
                     "vi": ["GPT dải cáp ×2 · box", "GPT cả khung · box", "Qwen 4B cả khung*", "GPT cả khung · điểm"]},
               series=[("F1", (0.44, 0.26, 0.07, 0.04))],
               ctitle={"en": "Defect-level F1 (LineVue gold v1)", "vi": "F1 mức vết (Gold LineVue v1)"},
               colors=["GPT"], per_point=["GPT", "GPT", "QWEN", "GPT"], maxv=0.6),
    stats=[("29 → 58", {"en": "defects found: full frame → cable strip ×2", "vi": "vết tìm được: cả khung → dải cáp ×2"}, "GPT"),
           ("0.74 → 0.77", {"en": "precision — about the same", "vi": "precision — gần như giữ nguyên"}, "GPT"),
           ("130 / 188", {"en": "defects still missed (recall 0.31)", "vi": "vết vẫn sót (recall 0,31)"}, "INK")],
    bullets={"en": [("Same question: ", "only the input changed — the cable strip, zoomed ×2."),
                    ("Why: ", "small marks get larger; background was not the issue (0 / 39 boxes off the cable)."),
                    ("Not yet separated: ", "crop vs zoom effect. *Qwen: 20 images, other conditions.")],
             "vi": [("Cùng câu hỏi: ", "chỉ đổi ảnh đưa vào — dải cáp, phóng ×2."),
                    ("Vì sao: ", "vết nhỏ to lên; nền không phải vấn đề (0 / 39 box ngoài cáp)."),
                    ("Chưa tách: ", "tác dụng cắt và phóng. *Qwen: 20 ảnh, khác điều kiện.")]},
    key={"en": "Before asking GPT, crop the cable strip and zoom ×2 — it doubles what GPT finds.",
         "vi": "Trước khi hỏi GPT, cắt dải cáp và phóng ×2 — GPT tìm được gấp đôi."},
    source={"en": "Source: EXP-038 §4–4b, results/score_gold_v1.json · cable strip run: 50 calls, ~0.30 USD, 7.6 s / image",
            "vi": "Nguồn: EXP-038 §4–4b, results/score_gold_v1.json · lượt dải cáp: 50 lượt, ~0,30 USD, 7,6 s / ảnh"},
    say={"en": "Third finding, now on LineVue. We built our own answer key — 50 images, 188 defects. With the same open question, "
               "sending only the cable strip zoomed ×2 instead of the full frame doubled the defects GPT found, from 29 to 58, with "
               "precision about the same, 0.74 to 0.77. GPT never boxed the background, so the gain most likely comes from resolution. "
               "But it still misses 130 of 188.",
         "vi": "Phát hiện thứ ba, trên LineVue. Chúng tôi tự dựng đáp án — 50 ảnh, 188 vết. Cùng câu hỏi mở, chỉ gửi dải cáp phóng ×2 "
               "thay cho cả khung đã nhân đôi số vết GPT tìm được, từ 29 lên 58, precision gần như giữ nguyên, 0,74 lên 0,77. GPT không "
               "khoanh nền, nên phần lợi nhiều khả năng do độ phân giải. Nhưng vẫn sót 130 / 188."}))

S.append(dict(
    kind="image", img="w_crop_input_{lang}.jpg",
    title={"en": "What GPT receives: full frame vs ×2 cable strip", "vi": "GPT nhận gì: cả khung so với dải cáp ×2"},
    sub={"en": "The cable is ~18 % of the frame width; the strip keeps only the cable and doubles its size",
         "vi": "Cáp chỉ ~18 % bề ngang khung; dải cáp chỉ giữ cáp và phóng gấp đôi"},
    key={"en": "Give GPT only what matters, large enough to see.", "vi": "Chỉ đưa GPT phần cần nhìn, đủ to để thấy."},
    source={"en": "Figure: EXP-038 figs/l1_vs_l2_input.jpg · strip from the cable mask (EXP-022)",
            "vi": "Hình: EXP-038 figs/l1_vs_l2_input.jpg · dải lấy từ mask cáp (EXP-022)"},
    say={"en": "This is what GPT actually receives. Left, the full 1920 by 1080 frame: the cable is only the red box, the rest is "
               "ground, brackets and clamps. Right, only the cable strip, 347 pixels wide, zoomed to 694 by 2160. Same question, twice "
               "the defects found.",
         "vi": "Đây là thứ GPT thực sự nhận. Trái, cả khung 1920 × 1080: cáp chỉ là khung đỏ, còn lại là nền, giá đỡ, kẹp. Phải, chỉ dải "
               "cáp rộng 347 px, phóng thành 694 × 2160. Cùng câu hỏi, tìm gấp đôi."}))

S.append(dict(
    kind="chart",
    title={"en": "Keep the whole strip — small tiles hurt GPT", "vi": "Giữ cả dải cáp — cắt ô nhỏ làm GPT kém đi"},
    sub={"en": "Same 50 images: GPT run on the 150 small tiles built for the local Qwen model vs on the whole cable strip",
         "vi": "Cùng 50 ảnh: GPT chạy trên 150 ô nhỏ làm cho Qwen tại chỗ so với trên cả dải cáp"},
    chart=dict(cats={"en": ["Qwen 4B · tiles", "GPT · same tiles", "GPT · whole strip ×2"],
                     "vi": ["Qwen 4B · ô nhỏ", "GPT · cùng ô nhỏ", "GPT · cả dải ×2"]},
               series=[("Precision", (0.243, 0.190, 0.773)), ("Recall", (0.090, 0.330, 0.309))],
               ctitle={"en": "Precision and recall @ IoU 0.3", "vi": "Precision và recall @ IoU 0,3"},
               colors=["P_COL", "R_COL"], maxv=1.0),
    stats=[("62 vs 17", {"en": "defects found on the same tiles: GPT vs Qwen", "vi": "vết tìm được trên cùng ô: GPT so với Qwen"}, "GPT"),
           ("0.19", {"en": "GPT precision on tiles — many wrong boxes", "vi": "precision GPT trên ô — nhiều box sai"}, "GPT"),
           ("0.77", {"en": "GPT precision on the whole strip", "vi": "precision GPT trên cả dải"}, "GPT")],
    bullets={"en": [("Model matters: ", "same tiles and question → GPT finds ~4× more than Qwen."),
                    ("Input matters too: ", "tiles cost GPT its precision (0.19 vs 0.77)."),
                    ("Caveat: ", "crop, question and number of calls differ between the GPT runs.")],
             "vi": [("Model quan trọng: ", "cùng ô và câu hỏi, GPT tìm gấp ~4 lần Qwen."),
                    ("Ảnh vào cũng quan trọng: ", "cắt ô làm GPT mất precision (0,19 so với 0,77)."),
                    ("Hạn chế: ", "hai lượt GPT khác nhau cả cách cắt, câu hỏi và số lượt gọi.")]},
    key={"en": "One image, one whole cable strip, one call — don't cut it into small tiles for GPT.",
         "vi": "Một ảnh, một dải cáp nguyên, một lượt gọi — không cắt ô nhỏ cho GPT."},
    source={"en": "Source: EXP-041 results/ladder.md (tiles: 150 calls, ~0.77 USD) · results/screen.md",
            "vi": "Nguồn: EXP-041 results/ladder.md (ô: 150 lượt, ~0,77 USD) · results/screen.md"},
    say={"en": "We also tried GPT on exactly the small tiles we built for the local Qwen model. On the same tiles and question, GPT "
               "finds about four times more defects than Qwen — 62 versus 17. But its precision drops to 0.19, compared with 0.77 on "
               "the whole strip. So for GPT we keep one whole cable strip per image.",
         "vi": "Chúng tôi cũng thử GPT trên đúng các ô nhỏ làm cho Qwen tại chỗ. Cùng ô và câu hỏi, GPT tìm gấp khoảng bốn lần Qwen — 62 so "
               "với 17. Nhưng precision tụt còn 0,19, so với 0,77 trên cả dải. Vậy với GPT, giữ một dải cáp nguyên cho mỗi ảnh."}))

S.append(dict(
    kind="chart",
    title={"en": "4 · GPT misses small, faint marks and strand gaps", "vi": "4 · GPT sót vết nhỏ, mờ và khe hở sợi"},
    sub={"en": "Where the 188 gold defects came from — each source finds a different group",
         "vi": "188 vết gold đến từ nguồn nào — mỗi nguồn tìm một nhóm khác nhau"},
    chart=dict(cats={"en": ["Anomaly heat maps only", "GPT involved", "Drawn by hand", "Qwen"],
                     "vi": ["Chỉ vùng nóng anomaly", "Có GPT", "Vẽ tay", "Qwen"]},
               series=[("n", (126, 60, 2, 0))],
               ctitle={"en": "Gold defects by proposal source", "vi": "Vết gold theo nguồn đề xuất"},
               colors=["HEAT"], per_point=["HEAT", "GPT", "ANDY", "QWEN"], maxv=150, integer=True),
    stats=[("24 / 45", {"en": "images with defects where GPT finds none, in both passes",
                        "vi": "ảnh có vết mà GPT không trúng vết nào, cả 2 lần"}, "GPT"),   # sửa v0.7 (CA-040): v0.4–v0.6 ghi sai "4 / 50"
           ("1 / 36", {"en": "strand gaps (spaced strand) found by GPT", "vi": "khe hở sợi (spaced strand) GPT tìm được"}, "GPT"),
           ("126", {"en": "defects only the local heat maps proposed", "vi": "vết chỉ vùng nóng tại chỗ đề xuất"}, "HEAT")],
    bullets={"en": [("Small, faint: ", "e.g. G002 / G004 / G007 / G009: 12 marks of 0.1–0.2 % of the frame."),
                    ("Strand gaps: ", "long, low-contrast gaps are almost invisible to GPT."),
                    ("Caveat: ", "gold built from machine proposals favours those sources.")],
             "vi": [("Nhỏ, mờ: ", "vd G002 / G004 / G007 / G009: 12 vết chỉ 0,1–0,2 % khung."),
                    ("Khe hở sợi: ", "khe dài, tương phản thấp — GPT gần như không thấy."),
                    ("Hạn chế: ", "gold dựng từ đề xuất máy nên nguồn đã góp được lợi.")]},
    key={"en": "GPT cannot be the only draft source — small, faint defects and strand gaps need another detector.",
         "vi": "GPT không thể là nguồn nháp duy nhất — vết nhỏ, mờ và khe hở sợi cần bộ dò khác."},
    source={"en": "Source: provenance count in gold v1 annotations · EXP-038 §4b (per image) · EXP-041 results/screen.md (spaced strand)",
            "vi": "Nguồn: đếm provenance trong gold v1 · EXP-038 §4b (từng ảnh) · EXP-041 results/screen.md (spaced strand)"},
    say={"en": "Fourth finding: what GPT misses. Of the 188 defects in the answer key, 126 were proposed only by local anomaly heat maps; "
               "GPT was involved in 60. In 24 of the 45 images that have defects, GPT does not hit a single one — in either pass. Many "
               "of these are small, thin, faint marks. And strand gaps are almost invisible: GPT finds 1 of 36. Caveat: the key itself "
               "was built from machine proposals.",
         "vi": "Phát hiện thứ tư: GPT sót gì. Trong 188 vết đáp án, 126 vết chỉ do vùng nóng anomaly tại chỗ đề xuất; GPT góp 60. Ở 24 / 45 "
               "ảnh có vết, GPT không trúng vết nào — ở cả hai lần. Nhiều vết là vết nhỏ, mảnh, mờ. Khe hở sợi gần như vô hình: GPT tìm "
               "1 / 36. Hạn chế: chính đáp án được dựng từ đề xuất của máy."}))

S.append(dict(
    kind="image", img="w_misses_{lang}.jpg",
    title={"en": "Defects GPT misses — even on the ×2 strip", "vi": "Vết GPT bỏ sót — kể cả trên dải ×2"},
    sub={"en": "6 LineVue images: 4 of the 24 fully missed (G002 / G004 / G007 / G009) vs 2 mostly found (G005 / G012)",
         "vi": "6 ảnh LineVue: 4 trong 24 ảnh sót hết (G002 / G004 / G007 / G009) so với 2 ảnh tìm được phần lớn (G005 / G012)"},
    key={"en": "Cropping helps GPT on visible marks, not on the smallest, faintest ones.",
         "vi": "Cắt cáp giúp GPT với vết thấy rõ, không với vết nhỏ, mờ nhất."},
    source={"en": "Figure: built from EXP-038 per-image results (results/per_image_l1_l2.json)",
            "vi": "Hình: dựng từ kết quả từng ảnh EXP-038 (results/per_image_l1_l2.json)"},
    say={"en": "Here are four of the images GPT misses completely, next to two images where it does well. Each tile shows the answer key, "
               "GPT on the full frame and GPT on the zoomed strip. On the left the marks are tiny and faint — neither pass finds them. "
               "Two of these images were tagged 'good' by the customer, yet they have defects.",
         "vi": "Đây là bốn trong số các ảnh GPT sót hoàn toàn, cạnh hai ảnh GPT làm tốt. Mỗi ô có đáp án, GPT cả khung và GPT dải phóng to. Bên trái vết "
               "rất nhỏ và mờ — cả hai lần đều không thấy. Hai trong số này khách gắn 'good' nhưng có vết."}))

S.append(dict(
    kind="obstacles",
    title={"en": "Obstacles", "vi": "Trở ngại"},
    sub={"en": "Same 50 images, same GPT output — only the yardstick changes", "vi": "Cùng 50 ảnh, cùng kết quả GPT — chỉ đổi thước đo"},
    chart=dict(cats={"en": ["GPT full frame", "GPT cable strip ×2", "Qwen 4B (20 images)"],
                     "vi": ["GPT cả khung", "GPT dải cáp ×2", "Qwen 4B (20 ảnh)"]},
               series=[("customer tags", (0.70, 0.71, 0.50)), ("our gold", (0.96, 1.00, 0.85))],
               names={"en": ["Customer good / anomaly tags", "Our gold set"], "vi": ["Nhãn good / anomaly của khách", "Gold tự dựng"]},
               ctitle={"en": "Image-level precision, same predictions", "vi": "Precision cấp ảnh, cùng dự đoán"},
               colors=["MUTED", "QWEN"], maxv=1.0),
    items={"en": [("No defect-level labels from the customer. ",
                   "Only a good / anomaly tag per image, and 20 of 25 'good' images have defects → scores off by up to 0.35. "
                   "We built our own gold set (50 images, 188 defects)."),
                  ("Gold set is not independent yet. ", "126 / 188 defects came from heat-map proposals → those sources look better than they are."),
                  ("GPT is blind to small, faint defects. ", "No prompt or crop fixed it so far.")],
           "vi": [("Khách không có nhãn mức vết. ",
                   "Chỉ có nhãn good / anomaly cả ảnh, và 20 / 25 ảnh 'good' có vết → điểm lệch tới 0,35. Đã tự dựng gold (50 ảnh, 188 vết)."),
                  ("Gold chưa độc lập. ", "126 / 188 vết đến từ đề xuất vùng nóng → nguồn đó trông tốt hơn thực tế."),
                  ("GPT không thấy vết nhỏ, mờ. ", "Đến nay chưa prompt hay cách cắt nào khắc phục được.")]},
    key={"en": "Without our own gold set nothing could be measured; the next one must be labelled blind.",
         "vi": "Không có gold tự dựng thì không đo được gì; bộ tiếp theo phải gán nhãn mù."},
    source={"en": "Source: EXP-038 §4 (before / after table) · gold v1 provenance", "vi": "Nguồn: EXP-038 §4 (bảng trước / sau) · provenance gold v1"},
    say={"en": "The obstacles. First, the customer data has no defect-level labels, only a good or anomaly tag per image, and 20 of 25 "
               "'good' images actually have defects. The chart shows the same GPT output scored two ways: with the customer tags, "
               "precision looks like 0.70; with our gold set it is 0.96. Without our own gold set we could not measure anything. "
               "Second, that gold set is not independent yet, because most defects came from machine proposals. Third, GPT does not "
               "see small, faint defects.",
         "vi": "Các trở ngại. Thứ nhất, dữ liệu khách không có nhãn mức vết, chỉ có nhãn good hoặc anomaly cả ảnh, và 20 / 25 ảnh 'good' "
               "thực ra có vết. Biểu đồ là cùng kết quả GPT chấm hai cách: theo nhãn khách precision trông như 0,70; theo gold tự dựng là "
               "0,96. Không có gold riêng thì không đo được gì. Thứ hai, gold đó chưa độc lập vì phần lớn vết đến từ đề xuất của máy. Thứ "
               "ba, GPT không thấy vết nhỏ, mờ."}))

# (v0.5, Andy #1358) Slide "Proposal: GPT boxes + anomaly heat maps" (F1 0,44 → 0,58) đã TÁCH khỏi bộ họp tuần — giữ ở deck nội bộ
# v0.3 (slide 13); chỉ báo cáo tuần sau khi kiểm độc lập (gán nhãn mù) đạt.

S.append(dict(
    kind="plan",
    title={"en": "Plan", "vi": "Kế hoạch"},
    steps={"en": [("Independent blind check", "New LineVue images labelled without seeing any proposal; score the candidate draft sources once. Results next week."),
                  ("Continue the LineVue pipeline", "Drafts reviewed in CVAT → train our own detector on the reviewed labels. Details next week."),
                  ("Questions for James", "Do strand gaps (spaced strand) and staining / discoloration count as defects — and how are they defined?")],
           "vi": [("Kiểm độc lập, gán nhãn mù", "Ảnh LineVue mới gán nhãn không xem đề xuất; chấm các nguồn nháp ứng viên một lần. Kết quả tuần sau."),
                  ("Tiếp tục pipeline LineVue", "Nháp được duyệt trên CVAT → train bộ dò riêng trên nhãn đã duyệt. Chi tiết tuần sau."),
                  ("Câu hỏi cho James", "Khe hở sợi (spaced strand) và vết ố / đổi màu có tính là lỗi không — định nghĩa thế nào?")]},
    key={"en": "Next week: the LineVue pipeline in detail.", "vi": "Tuần sau: trình bày chi tiết pipeline LineVue."},
    say={"en": "Next steps. One: an independent check on new images labelled blind, scored once. Two: continue the LineVue pipeline — "
               "reviewed drafts, then our own detector; I will present that in detail next week. Three: two questions for James — do "
               "strand gaps and staining count as defects, and how should we define them?",
         "vi": "Việc tiếp. Một: kiểm độc lập trên ảnh mới gán nhãn mù, chấm một lần. Hai: tiếp tục pipeline LineVue — nháp được duyệt, rồi "
               "bộ dò riêng; tuần sau tôi trình bày chi tiết. Ba: hai câu hỏi cho James — khe hở sợi và vết ố có tính là lỗi không, và "
               "định nghĩa thế nào?"}))

# ------------------------------------------------------------------------------------------------------------------------
# NGUYÊN VĂN PROMPT (Andy #1359) — chép từ EXP-037 config.yaml (context / prompts / classes); dùng cho báo cáo C, kịch bản B,
# notebook D. Định nghĩa lớp = Table S1 bài báo bộ dữ liệu công khai CableInspect-AD (EXP-037 README §2b).
CONTEXT = ("This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; "
           "ignore the background, clamps, bolts and support hardware.")
PROMPTS = {
    "open_box": ("Find every defect on the cable that may need repair. For each defect give one tight bounding box and a short name "
                 "(1-3 words) describing the defect. Coordinates are integers on a 0-1000 scale relative to the image width and height. "
                 "Output only a JSON list: [{\"bbox_2d\": [x1, y1, x2, y2], \"label\": \"<name>\"}]. If there is no defect, output []."),
    "open_point": ("Find every defect on the cable that may need repair. For each defect give one point on the defect and a short name "
                   "(1-3 words) describing the defect. Coordinates are integers on a 0-1000 scale relative to the image width and height. "
                   "Output only a JSON list: [{\"point_2d\": [x, y], \"label\": \"<name>\"}]. If there is no defect, output []."),
    "closed_box": ("Find every instance of the defect type \"{cls}\" on the cable. For each instance give one tight bounding box. "
                   "Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: "
                   "[{\"bbox_2d\": [x1, y1, x2, y2], \"label\": \"{cls}\"}]. If there is no \"{cls}\", output []."),
    "closed_point": ("Find every instance of the defect type \"{cls}\" on the cable. For each instance give one point on it. "
                     "Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: "
                     "[{\"point_2d\": [x, y], \"label\": \"{cls}\"}]. If there is no \"{cls}\", output []."),
    "definition_suffix": " Definition of \"{cls}\": {definition}",
}
DEFINITIONS = {
    "spaced strand": "Strands separated. Light: gap opens but the inner layer is not visible. Important: the next inner layer of strands is visible.",
    "deposit": "Foreign material on the surface. Light: smaller than the width of one strand. Important: larger than one strand width.",
    "broken strand": "Partial: strand deformed but still continuous. Complete: fully broken but still in place. Extracted: broken and sticking out of the cable.",
    "long scratch": "Elongated abrasion along the strands. Light: scratch narrower than 1/3 of a strand width. Important: wider than 1/3.",
    "crushed": "Strands flattened / dented. Light: dented area smaller than one strand width. Important: larger.",
    "welded strand": "Strands fused (arc / heat). Superficial: strands still individually recognisable. Partial: strands stuck together. Deep: a strand is fully cut by the weld.",
    "bent strand": "Strand bent out of its lay. Light: deformation smaller than one strand width. Important: larger.",
}
# Bảng so sánh 3 cách hỏi (số V0: EXP-037 §4.2 Hydro DEV20 — box P / R / F1; "gán sai lớp" = box mang lớp khác lớp chuyên gia)
ASK_STYLES = [
    ("Open question", "1 call per image", "GPT decides what is a defect and names it freely (1–3 words).",
     "Finds the defects with few false boxes; names vary between runs.", "0.92 / 0.55 / 0.69"),
    ("Closed question (one class per call)", "7 calls per image, one per class",
     "We name one class (e.g. \"deposit\") and ask GPT to box every instance of it; \"[]\" if none.",
     "GPT tends to say yes: it boxes something for classes that are not there (61 / 121 calls) and gives one region several classes.",
     "0.13 / 0.55 / 0.20"),
    ("Closed question + definition", "7 calls per image",
     "Same as closed, plus the expert definition of that class appended to the question.",
     "No improvement: false classes remain (69 / 121 calls on absent classes).", "0.12 / 0.65 / 0.20"),
]
