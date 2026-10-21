"""LVL-RPT-022 — lời thuyết trình từng slide (Andy #1335: "diễn giải dễ hiểu, lời nói, văn gọn; tôi dùng bài này nói, slide trình
chiếu"). Một nguồn duy nhất cho: ghi chú người nói trong 2 deck + Word kịch bản. Số khớp slide (V0, nguồn ở chân slide).
Mỗi mục: (tiêu đề slide, lời nói). Thứ tự = thứ tự slide trong build_deck.py / build_deck_en.py (21 slide)."""

VI = [
    ("Bìa",
     "Chào mọi người. Hôm nay tôi báo cáo hai việc. Một là kết quả thử GPT trên ảnh LineVue. Hai là pipeline gán nhãn "
     "của tôi đã chạy tới đâu. Mọi con số trong bài đều lấy từ kết quả thí nghiệm thật, nguồn ghi ở chân mỗi trang."),
    ("Ba điều cần nhớ",
     "Nếu chỉ nhớ ba điều thì là thế này. Thứ nhất, GPT là nguồn khoanh vùng lỗi tốt nhất mà chúng tôi đã đo, nhưng vẫn bỏ "
     "sót khoảng hai phần ba số vết và không gọi đúng tên lỗi. Thứ hai, pipeline một người dùng đã chạy thật từ đầu đến cuối, "
     "có kiểm bằng số. Thứ ba, hướng tốt nhất hiện nay là GPT kết hợp bản đồ vùng bất thường, rồi tiến tới model riêng của dự án."),
    ("Phần 1 — Thử nghiệm GPT",
     "Phần một là GPT. Có hai thí nghiệm, cùng làm ngày 19 tháng 10. EXP-037 hỏi: GPT có nhìn ra lỗi không, và nên chỉ chỗ "
     "bằng khung hay bằng điểm. EXP-038 dựng bộ đáp án 188 vết do tôi xác minh, rồi chấm lại mọi nguồn trên cùng thước."),
    ("Box tốt hơn điểm",
     "Câu hỏi đầu tiên: nên hỏi GPT thế nào, và nên chỉ chỗ lỗi bằng khung hay bằng điểm. Biểu đồ có năm cách, đo trên 20 ảnh "
     "Hydro có nhãn chuyên gia. Hỏi mở, chỉ bằng khung: F1 0,69, cao nhất, độ chính xác 0,92. Hỏi mở, chỉ bằng điểm: 0,32. "
     "Hỏi từng loại lỗi một: F1 tụt còn 0,20 — số vết tìm được vẫn như cũ, nhưng khoanh sai rất nhiều, độ chính xác chỉ 0,12. "
     "Thêm định nghĩa chuyên gia vào câu hỏi vẫn 0,20. Qwen 4B hỏi từng loại: 0,08. Bên phải là chất lượng SAM 3 tô vùng lỗi: "
     "từ khung GPT được 0,425, gần mốc khung chuyên gia 0,483 — mốc này chỉ tính trên 8 vết Hydro có mask nên để tham khảo. "
     "Từ điểm chỉ 0,137. Kết luận: hỏi mở và dùng khung."),
    ("Hình — box và điểm trên LineVue",
     "Đây là ví dụ trên ảnh LineVue. Cột trái là Qwen: nó khoanh bu-lông hoặc khoanh cả sợi cáp. Cột giữa là GPT dùng khung: "
     "khoanh đúng vết trên sợi. Cột phải là GPT dùng điểm: SAM 3 tô tím cả sợi cáp, vì một điểm trên các sợi xoắn giống nhau "
     "không cho biết vết bắt đầu và kết thúc ở đâu."),
    ("Hỏi theo từng lớp gây đồng ý giả",
     "Tiếp theo là câu hỏi đóng. Nếu hỏi GPT về một loại lỗi cố định — ví dụ \"có deposit không?\" — GPT gặp khó. Nó hay trả lời "
     "\"có\" và khoanh một vùng, kể cả khi ảnh không có deposit. Chuyện này xảy ra 61 trên 121 lần hỏi. Thêm định nghĩa chuyên gia "
     "cũng không giúp được. Vì vậy, máy chỉ tìm vị trí lỗi, còn loại lỗi do người quyết định."),
    ("Hình — một vùng nhiều lớp",
     "Mỗi hàng là một ảnh cáp, hỏi theo ba cách — câu hỏi ghi ngay dưới mỗi cột. Cột trái: hỏi mở, \"tìm mọi lỗi và đặt tên\". "
     "Cột giữa: hỏi đóng từng loại, \"có deposit không?\", rồi \"có sợi đứt không?\"… Cột phải: vẫn hỏi đóng, thêm định nghĩa của "
     "chuyên gia. Hàng trên: chuyên gia đánh dấu sợi hàn — khung xanh nhỏ bên phải. Cả ba cột GPT đều khoanh đúng chỗ này. Hỏi mở, "
     "GPT gọi là \"hư sợi\". Hỏi đóng, GPT trả lời \"có\" cho cả deposit, sợi đứt, dập và sợi hàn — chỉ sợi hàn là đúng. Khung "
     "xanh dài bên trái là khe hở giữa sợi, GPT lần nào cũng sót. Vậy GPT giỏi tìm chỗ lỗi, không giỏi nói đó là lỗi gì."),
    ("GPT cắt cáp ×2 mạnh nhất",
     "Trên LineVue, chúng tôi dựng bộ đáp án 50 ảnh, 188 vết, tôi xác minh qua hai vòng. Chấm theo từng vết, GPT trên dải cáp "
     "cắt và phóng to hai lần đạt F1 0,44, là cao nhất. Độ chính xác 0,77, tức ít khoanh sai. Một phát hiện phụ: 20 trên 25 ảnh "
     "khách đánh dấu là tốt thực ra có vết, nên nhãn tốt / lỗi theo ảnh không đủ để đo."),
    ("Hình — cả khung và dải cáp",
     "Cách đưa ảnh cho GPT rất quan trọng. Bên trái là cả khung hình, cáp chỉ chiếm phần nhỏ, còn lại là nền và giá đỡ. Bên "
     "phải là chỉ dải cáp, phóng to hai lần. Chỉ đổi cách đưa ảnh như vậy, GPT tìm được gấp đôi số vết, từ 29 lên 58, mà vẫn "
     "giữ độ chính xác."),
    ("Điều GPT chưa làm được",
     "Nhưng GPT vẫn sót 130 trên 188 vết, tức khoảng 69 phần trăm. Biểu đồ cho thấy nguồn gốc các vết trong bộ đáp án: 126 vết "
     "chỉ do bản đồ vùng bất thường phát hiện, như DINOv2 hay PatchCore, chạy tại chỗ và rất nhanh. GPT góp 60 vết. Mỗi nguồn "
     "tìm một nhóm vết khác nhau. Lưu ý: bộ đáp án dựng từ đề xuất của máy, nên nguồn nào góp đề xuất thì được lợi khi chấm."),
    ("Hình — vết GPT bỏ sót",
     "Đây là mười ảnh đầu. Mỗi ảnh có ba dải: đáp án của tôi, GPT cả khung, và GPT dải cáp. Bốn ảnh G002, G004, G007, G009 bị "
     "sót toàn bộ. Điểm chung là vết nhỏ, mảnh, độ tương phản thấp. Đây chính là chỗ GPT yếu."),
    ("Phần 2 — Pipeline LineVue",
     "Phần hai là pipeline của tôi. Tôi bám theo quy trình 13 ô trong slide của James. Có ba thí nghiệm chính: EXP-039 chạy "
     "Stage 2 trên Hydro, EXP-040 chạy hết quy trình trên LineVue, và EXP-041 sửa đầu vào rồi so sánh các model cho công bằng."),
    ("Quy trình đã chạy tới đâu",
     "Tóm tắt theo bốn nhóm. Cold start, ô 0 đến 5, đã chạy và đo xong. Stage 1, người sửa nháp trên CVAT, đã chạy tới ô 10; "
     "nhưng nháp của Qwen làm tôi mất thời gian hơn tự vẽ, nên dừng ở đó. Stage 2 đã chạy qua pipeline trên Hydro, chưa train "
     "trên LineVue. Phần nền tảng gồm sổ ghi, phân vai dữ liệu và chặn rò rỉ đã xong, có 391 bài kiểm tra tự động."),
    ("Nền tảng kiểm bằng số",
     "Trước khi kết luận model tốt hay xấu, tôi phải chắc đầu vào đúng. Kết quả kiểm: toạ độ từ ảnh qua SAM 3 tới CVAT lệch 0 "
     "pixel, vùng tô đọc lại từ CVAT trùng khít 100 phần trăm, và 150 trên 150 ô ảnh được phóng đúng thiết kế. Lần chạy trước "
     "bị lẫn lỗi đầu vào, nên lần này mọi so sánh đều cùng ảnh, cùng đáp án, cùng cách chấm."),
    ("Hình — kiểm toạ độ xuyên suốt",
     "Hình này là một ảnh nhiều vết. Khung cam là Qwen tìm, vùng xanh là SAM 3 tô, vùng tím là đọc lại từ CVAT. Ba lớp trùng "
     "khít, nên đường dữ liệu không có lỗi. Ba nháp đều trúng vết thật. Nhưng sáu trên mười vết nhỏ bị sót, vì Qwen chỉ trả "
     "một khung cho mỗi ô ảnh."),
    ("Qwen tại chỗ: tốt nhất 0,19",
     "Chúng tôi thử 13 cấu hình cho Qwen chạy tại chỗ. Cột xanh là Qwen, tăng dần từ 0,02 lên 0,19. Cột cam là GPT làm mốc, "
     "0,44. Nút thắt là Qwen chỉ trả một khung mỗi lần hỏi và hay khoanh cả ô ảnh. Thêm lượt hỏi thì tìm thêm vết nhưng sai "
     "nhiều hơn. Không cấu hình nào qua cổng chất lượng, nên chúng tôi dừng tối ưu Qwen."),
    ("Hình — Qwen khoanh cả ô",
     "Đây là ví dụ nút thắt. Ở cả ba ô, Qwen trả về một khung to gần bằng ô, khung đỏ nét đứt. Bộ lọc bỏ các khung này, nên ảnh "
     "không còn nháp nào, dù có vết lớn rõ ràng. Trên 50 ảnh, 51 phần trăm khung của Qwen bị như vậy; GPT cùng điều kiện chỉ 7."),
    ("Cùng đường xử lý: GPT gấp ~4 lần",
     "Để so công bằng, tôi cho GPT chạy đúng cùng ô ảnh và cùng câu hỏi với Qwen. GPT tìm 62 vết, Qwen 17, gấp khoảng bốn lần. "
     "Vậy khả năng tìm vết là do model. Nhưng khi GPT dùng cách cắt riêng của nó, độ chính xác lên tới 0,77. Nên với GPT, "
     "giữ cách cắt dải cáp riêng là tốt nhất. Chi phí lần chạy này khoảng 0,77 đô."),
    ("Ứng viên tốt nhất: GPT + vùng nóng",
     "Ứng viên tốt nhất hiện nay là giữ toàn bộ khung GPT, rồi thêm một đến ba vùng bất thường mỗi ảnh. F1 tăng từ 0,44 lên "
     "0,58. Nhưng phải nói rõ: bộ đáp án được dựng phần lớn từ chính các vùng bất thường này, nên con số đang bị thổi phồng. "
     "Muốn tin được, phải kiểm trên ảnh mới mà tôi tự vẽ đáp án, không xem đề xuất của máy."),
    ("GPT dùng ở đâu",
     "GPT đang được dùng ở bốn chỗ: gợi ý vết khi dựng bộ đáp án, làm thước so sánh model, ứng viên làm nháp cho Stage 1, và "
     "phản biện thiết kế. Có ba chỗ chúng tôi cố ý không dùng: không để GPT tự gán loại lỗi, không train model từ nhãn GPT chưa "
     "duyệt, và chỉ dùng cho dữ liệu LineVue. Tổng chi phí GPT tới nay khoảng 6 đô."),
    ("Bước tiếp và quyết định",
     "Bốn bước tiếp. Một, kiểm độc lập: 50 ảnh mới, tôi vẽ đáp án không xem đề xuất, rồi chấm một lần. Hai, Stage 2 trên LineVue: "
     "tạo nhãn người duyệt rồi train RF-DETR. Ba, mục tiêu vượt GPT trên dữ liệu độc lập: độ chính xác từ 0,70, độ phủ từ 0,50. "
     "Bốn, cần James xác nhận khe hở giữa sợi và vết ố có tính là lỗi không. Xin cảm ơn, mời mọi người đặt câu hỏi."),
]

EN = [
    ("Cover",
     "Hello everyone. Today I'll cover two things: what we learned from testing GPT on LineVue images, and how far my labeling "
     "pipeline has come. Every number comes from a real experiment; the source is at the bottom of each slide."),
    ("Three takeaways",
     "If you remember only three things: First, GPT is the best defect locator we have measured, but it still misses about two "
     "thirds of the defects and can't name them reliably. Second, the single-user pipeline now runs end to end for real, checked "
     "with numbers. Third, the best direction today is GPT plus anomaly heat maps, leading to our own model."),
    ("Part 1 — GPT experiments",
     "Part one is GPT. Two experiments, both on October 19th. EXP-037 asked: can GPT see the defects, and should it point with a "
     "box or a dot? EXP-038 built a 188-defect answer key that I verified, then scored every source the same way."),
    ("Box beats point",
     "First question: how should we ask GPT, and should it mark a defect with a box or a point? The chart shows five ways, "
     "measured on 20 Hydro images with expert labels. Open question with a box: F1 0.69, the best, with precision 0.92. Open "
     "question with a point: 0.32. Asking one defect class at a time: F1 drops to 0.20 — it finds the same defects, but adds many "
     "wrong boxes; precision is only 0.12. Adding expert definitions to the question: still 0.20. Qwen 4B asked per class: 0.08. "
     "On the right is how well SAM 3 paints the defect: from a GPT box 0.425, close to the 0.483 reference from an expert box — "
     "that reference covers only 8 Hydro defects with masks, so treat it as a guide. From a point, only 0.137. Conclusion: ask "
     "openly and use boxes."),
    ("Figure — box vs point on LineVue",
     "Here is a LineVue example. Left is Qwen: it boxes bolts or the whole cable. Middle is GPT with a box: it hits the mark on the "
     "strand. Right is GPT with a point: SAM 3 paints the whole cable purple, because one dot on identical twisted strands doesn't "
     "say where the defect starts or ends."),
    ("Per-class questions cause false agreement",
     "Next: closed questions. If we ask GPT about one fixed class — for example, \"Is there a deposit?\" — GPT struggles. It tends "
     "to answer yes and draws a box, even when there is no deposit in the image. This happened in 61 of 121 such questions. "
     "Adding expert definitions did not help. So we let the machine find where the defect is, and a person decides what type it is."),
    ("Figure — one region, many classes",
     "Each row is one cable image, asked three ways — the question is written under each column. Left: an open question, \"find "
     "every defect and name it\". Middle: a closed question, one class at a time — \"is there a deposit?\", then \"is there a broken "
     "strand?\", and so on. Right: the same closed questions plus the expert's definition. Top row: the expert marked a welded strand "
     "— the small green box on the right. GPT boxes that spot in all three columns. Asked openly, it says \"strand damage\". Asked "
     "closed questions, it says yes to deposit, broken strand, crushed and welded strand — only welded strand is right. The long green "
     "box on the left is a strand gap, and GPT misses it every time. So GPT is good at finding where, not at saying what."),
    ("GPT on a ×2 cable crop is strongest",
     "On LineVue we built an answer key: 50 images, 188 defects, verified by me in two rounds. Scored defect by defect, GPT on the "
     "cropped, ×2 cable strip reaches F1 0.44 — the best — with precision 0.77, so few wrong boxes. Side finding: 20 of 25 images "
     "the customer tagged as good actually have defects, so image-level tags aren't enough to measure."),
    ("Figure — full frame vs cable strip",
     "How we hand the image to GPT matters a lot. Left: the full frame — the cable is a small part, the rest is background and "
     "brackets. Right: only the cable strip, zoomed ×2. Just this change doubled the defects GPT found, from 29 to 58, at the same "
     "precision."),
    ("What GPT can't do yet",
     "But GPT still misses 130 of 188 defects — about 69 percent. The chart shows where the answer-key defects came from: 126 were "
     "found only by anomaly heat maps such as DINOv2 and PatchCore, which run locally and fast. GPT contributed 60. Each source "
     "finds a different group. Caveat: the key was built from machine proposals, so contributing sources are favored when scored."),
    ("Figure — defects GPT misses",
     "These are the first ten images. Each shows three strips: my answer key, GPT on the full frame, and GPT on the cable strip. "
     "Images G002, G004, G007 and G009 are missed completely. What they share: small, thin, low-contrast marks. That's where GPT "
     "is weak."),
    ("Part 2 — LineVue pipeline",
     "Part two is my pipeline. I followed the 13-cell workflow in James's slides. Three main experiments: EXP-039 ran Stage 2 on "
     "Hydro, EXP-040 ran the whole workflow on LineVue, and EXP-041 fixed the inputs and compared models fairly."),
    ("How far the workflow has run",
     "In four groups. Cold start, cells 0 to 5: run and measured. Stage 1, a person fixing drafts in CVAT: run up to cell 10 — but "
     "Qwen's drafts took me longer to fix than drawing from scratch, so I stopped there. Stage 2 ran through the pipeline on Hydro, "
     "not yet trained on LineVue. The foundation — ledger, data roles, leak blocking — is done, with 391 automated tests."),
    ("Foundation verified with numbers",
     "Before judging any model, I had to be sure the inputs were right. Results: coordinates from image through SAM 3 to CVAT are "
     "off by 0 pixels, masks read back from CVAT match 100 percent, and 150 of 150 image tiles get the designed zoom. The earlier "
     "run was mixed with input errors, so now every comparison uses the same images, answer key and scoring."),
    ("Figure — coordinate check",
     "This is a multi-defect image. Orange boxes are what Qwen found, blue is what SAM 3 painted, purple is read back from CVAT. "
     "All three line up, so the data path is clean. All three drafts hit real defects. But six of ten small marks were missed, "
     "because Qwen gives only one box per tile."),
    ("Local Qwen: best 0.19",
     "We tried 13 configurations of Qwen running locally. Blue bars are Qwen, rising from 0.02 to 0.19. The orange bar is GPT as "
     "the reference, 0.44. The bottleneck: Qwen returns one box per question and often boxes the whole tile. More questions find "
     "more defects but add more errors. No configuration passed the quality gate, so we stopped tuning Qwen."),
    ("Figure — Qwen boxes the whole tile",
     "Here's the bottleneck. On all three tiles Qwen returned one box almost the size of the tile — the red dashed boxes. The "
     "filter drops them, so this image ends up with no drafts at all, despite a large visible defect. Across 50 images, 51 percent "
     "of Qwen's boxes are like this; GPT under the same conditions, only 7."),
    ("Same path: GPT ~4×",
     "For a fair comparison, I ran GPT on exactly the same tiles and question as Qwen. GPT found 62 defects, Qwen 17 — about four "
     "times more. So finding defects is about the model. But with its own cropping, GPT's precision goes up to 0.77, so for GPT we "
     "keep its own cable-strip path. This run cost about 77 cents."),
    ("Best candidate: GPT + heat maps",
     "The best candidate today: keep every GPT box and add one to three anomaly regions per image. F1 goes from 0.44 to 0.58. But "
     "to be clear: most of the answer key was built from these same heat maps, so this number is inflated. To trust it, we must "
     "test on new images where I draw the answers without seeing any machine proposals."),
    ("Where GPT is used",
     "GPT is used in four places: suggesting defects when building the answer key, as the benchmark for comparing models, as a "
     "draft candidate for Stage 1, and for design reviews. Three places we deliberately don't: GPT doesn't assign defect classes, "
     "we don't train on unreviewed GPT labels, and we use it only for LineVue data. Total GPT spend so far is about 6 dollars."),
    ("Next steps and decisions",
     "Four next steps. One, an independent check: 50 new images, I draw the answers without seeing proposals, scored once. Two, "
     "Stage 2 on LineVue: create reviewed labels and train RF-DETR. Three, a target to beat GPT on independent data: precision at "
     "least 0.70 and recall at least 0.50. Four, we need James to confirm whether strand gaps and staining count as defects. "
     "Thank you — happy to take questions."),
]
