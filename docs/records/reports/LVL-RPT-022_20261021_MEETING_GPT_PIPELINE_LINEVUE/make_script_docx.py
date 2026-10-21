"""LVL-RPT-022 — Word kịch bản thuyết trình (Andy #1335) từ script_text.py: mỗi slide một mục (số slide · tiêu đề · lời nói),
cỡ chữ dễ đọc khi nói. -> LVL-RPT-022_KICH_BAN_THUYET_TRINH_v0.2.docx (VI) + _EN.docx.
Chạy: python docs/records/reports/LVL-RPT-022_20261021_MEETING_GPT_PIPELINE_LINEVUE/make_script_docx.py"""
import sys
from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from script_text import EN, VI  # noqa: E402


def build(items, out, head, sub, label, minutes):
    d = Document()
    st = d.styles["Normal"]
    st.font.name, st.font.size = "Calibri", Pt(13)
    d.add_heading(head, level=1)
    p = d.add_paragraph(sub)
    p.runs[0].font.color.rgb = RGBColor(0x52, 0x51, 0x4E)
    words = sum(len(t.split()) for _, t in items)
    p2 = d.add_paragraph(minutes.format(n=len(items), w=words, m=round(words / 130)))
    p2.runs[0].font.color.rgb = RGBColor(0x52, 0x51, 0x4E)
    for k, (t, say) in enumerate(items, 1):
        h = d.add_paragraph()
        r = h.add_run(f"{label} {k} — {t}")
        r.bold, r.font.size = True, Pt(14)
        r.font.color.rgb = RGBColor(0x1E, 0x2A, 0x33)
        h.paragraph_format.space_before = Pt(12)
        b = d.add_paragraph(say)
        b.paragraph_format.space_after = Pt(6)
    d.save(out)
    print("->", out)


build(VI, HERE / "LVL-RPT-022_KICH_BAN_THUYET_TRINH_v0.2.docx",
      "LVL-RPT-022 — Kịch bản thuyết trình",
      "Đọc kèm deck LVL-RPT-022_MEETING_GPT_PIPELINE_LINEVUE_v0.2.pptx · cùng lời có trong ghi chú người nói (Presenter View).",
      "Slide", "{n} slide · ~{w} chữ · khoảng {m} phút nếu nói ~130 chữ / phút (chưa tính hỏi đáp).")
build(EN, HERE / "LVL-RPT-022_KICH_BAN_THUYET_TRINH_v0.2_EN.docx",
      "LVL-RPT-022 — Presentation script",
      "Read with deck LVL-RPT-022_MEETING_GPT_PIPELINE_LINEVUE_v0.2_EN.pptx · same text is in the speaker notes (Presenter View).",
      "Slide", "{n} slides · ~{w} words · about {m} minutes at ~130 words / minute (excluding Q&A).")
