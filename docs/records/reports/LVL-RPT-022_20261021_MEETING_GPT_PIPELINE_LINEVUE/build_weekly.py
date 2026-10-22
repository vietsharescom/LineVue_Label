"""LVL-RPT-022 v0.4 — deck họp tuần (A) VI + EN theo AIMS_MANUAL §15 (Andy #1357), đọc nội dung từ weekly_content.py.
Mỗi slide điểm chính: biểu đồ / hình ngay → gạch ý ngay dưới (S2) → dải "Takeaway / Ý chính" (S4) → nguồn (S5).
Dùng lại phần helper của build_deck.py (màu, chữ, thẻ, biểu đồ). Chạy sau weekly_figs.py:
  python docs/records/reports/LVL-RPT-022_20261021_MEETING_GPT_PIPELINE_LINEVUE/build_weekly.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_src = (HERE / "build_deck.py").read_text(encoding="utf-8").split("# 1 — bìa")[0]
sys.path.insert(0, str(HERE))
from weekly_content import S  # noqa: E402

VER = "v0.18"   # v0.18: thêm slide 7 hình Colab G012 6 cách hỏi (Andy #1388) · v0.17: cảnh báo SAM 3 trên CPU (Andy #1379) · v0.16: tên trên hình, vùng cho điểm, tự zoom (Andy #1377) · v0.15: INPUT mặc định full frame + tự chuyển full frame khi thiếu dải (Andy #1376) · v0.14: in rõ ô nào COMPARE bỏ qua (Andy #1375) · v0.13: COMPARE + lịch sử phiên + Drive + closed point (Andy #1374) · v0.12: ô MY_QUESTION (Andy #1370) · v0.11: demo chạy lại không hỏi lại key / không nạp lại SAM 3 (Andy #1368) · v0.10: Phần B demo form chứng minh từng phát hiện (Andy #1367) · v0.9: Phần B một ô + ô tick RUN_GPT + in xác nhận key (Andy #1366) · v0.8: notebook Phần B = thử ảnh của người dùng, công tắc RUN_GPT (Andy #1365) · v0.7: notebook tự chấm + vẽ từ kết quả nhúng (Andy #1364); slide 10 sửa 24 / 45 (CA-040) · v0.6: notebook D có Phần A kết quả + hình nhúng (Andy #1361) · v0.5: bỏ slide Proposal GPT + vùng nóng (Andy #1358 — báo cáo tuần sau khi kiểm độc lập đạt)
OUTS = {"vi": HERE / f"LVL-RPT-022_MEETING_GPT_PIPELINE_LINEVUE_{VER}.pptx",
        "en": HERE / f"LVL-RPT-022_MEETING_GPT_PIPELINE_LINEVUE_{VER}_EN.pptx"}
KEYLAB = {"en": "Takeaway: ", "vi": "Ý chính: "}


def build(lang):
    g = {"__file__": str(HERE / "build_deck.py"), "__name__": "deck_helpers"}
    exec(compile(_src, "build_deck.py (helpers)", "exec"), g)  # noqa: S102 — helper của chính repo
    Inches, Pt, MSO_SHAPE = g["Inches"], g["Pt"], g["MSO_SHAPE"]
    col = {k: g[k] for k in ("GPT", "QWEN", "HEAT", "ANDY", "INK", "MUTED", "P_COL", "R_COL")}

    def key(s, txt, dark=False):
        g["card"](s, Inches(0.6), Inches(6.3), Inches(12.1), Inches(0.55), fill="FFFFFF" if dark else g["DARK"])
        g["text"](s, Inches(0.85), Inches(6.38), Inches(11.7), Inches(0.45),
                  [(KEYLAB[lang], {"bold": True, "color": col["GPT"] if not dark else g["DARK"]}),
                   (txt, {"bold": True, "color": g["LIGHT"] if not dark else g["DARK"]})], size=16)

    def stat_s(s, x, y, w, big, lab, c):
        g["card"](s, x, y, w, Inches(1.4))
        g["text"](s, x + Inches(0.22), y + Inches(0.12), w - Inches(0.44), Inches(0.65), big, size=30, bold=True,
                  color=col[c], font=g["HEAD"])
        g["text"](s, x + Inches(0.22), y + Inches(0.8), w - Inches(0.44), Inches(0.55), lab, size=12, color=g["INK2"])

    def bullets(s, x, y, w, h, items):
        g["takeaway"](s, x, y, w, h, [[(b, {"bold": True}), t] for b, t in items])

    def chart(s, c, x, y, w, h):
        names = c.get("names", {}).get(lang)
        series = [(names[k] if names else n, v) for k, (n, v) in enumerate(c["series"])]
        ch = g["bar"](s, x, y, w, h, c["cats"][lang], series, c["ctitle"][lang], [col[k] for k in c["colors"]],
                      per_point=[col[k] for k in c["per_point"]] if c.get("per_point") else None, maxv=c["maxv"],
                      horizontal=c.get("horizontal", False))
        if c.get("integer"):
            ch.value_axis.tick_labels.number_format = "0"
            ch.plots[0].data_labels.number_format = "0"

    for d in S:
        k = d["kind"]
        if k == "cover":
            s = g["new"](dark=True)
            g["text"](s, Inches(0.8), Inches(2.1), Inches(11.7), Inches(1.6), d["title"][lang], size=38, bold=True, font=g["HEAD"],
                      color=g["LIGHT"])
            g["text"](s, Inches(0.8), Inches(3.9), Inches(11.5), Inches(0.6), d["sub"][lang], size=20, color="C9CED3")
            g["text"](s, Inches(0.8), Inches(5.6), Inches(11.5), Inches(0.5), d["by"][lang], size=16, color="C9CED3")
        elif k == "takeaways":
            s = g["new"]()
            g["title"](s, d["title"][lang])
            for n, (c, txt) in enumerate(d["cards"]):
                h1, h2 = txt[lang]
                y = Inches(1.45) + Inches(1.55) * n
                g["card"](s, Inches(0.6), y, Inches(12.1), Inches(1.38))
                g["dot"](s, Inches(0.9), y + Inches(0.36), Inches(0.66), col[c], str(n + 1), size=20)
                g["text"](s, Inches(1.9), y + Inches(0.18), Inches(10.5), Inches(0.5), h1, size=20, bold=True, font=g["HEAD"])
                g["text"](s, Inches(1.9), y + Inches(0.72), Inches(10.5), Inches(0.6), h2, size=15, color=g["INK2"])
            key(s, d["key"][lang])
        elif k in ("chart", "obstacles"):
            s = g["new"]()
            g["title"](s, d["title"][lang], d["sub"][lang])
            if k == "chart":
                chart(s, d["chart"], Inches(0.6), Inches(1.7), Inches(7.6), Inches(3.0))
                bullets(s, Inches(0.6), Inches(4.8), Inches(7.6), Inches(1.38), d["bullets"][lang])
                for n, (big, lab, c) in enumerate(d["stats"]):
                    stat_s(s, Inches(8.5), Inches(1.7) + Inches(1.52) * n, Inches(4.2), big, lab[lang], c)
            else:
                chart(s, d["chart"], Inches(0.6), Inches(1.7), Inches(6.2), Inches(4.45))
                bullets(s, Inches(7.1), Inches(1.7), Inches(5.6), Inches(4.45), d["items"][lang])
            key(s, d["key"][lang])
            g["source"](s, d["source"][lang])
        elif k == "tiles":
            s = g["new"]()
            g["title"](s, d["title"][lang], d["sub"][lang])
            for n, (big, lab, c) in enumerate(d["tiles"]):
                stat_s(s, Inches(0.6) + Inches(3.08) * n, Inches(1.8), Inches(2.85), big, lab[lang], c)
            bullets(s, Inches(0.6), Inches(3.5), Inches(12.1), Inches(2.6), d["bullets"][lang])
            key(s, d["key"][lang])
            g["source"](s, d["source"][lang])
        elif k == "image":
            from PIL import Image
            s = g["new"]()
            g["title"](s, d["title"][lang], d["sub"][lang])
            p = HERE / "figs" / d["img"].format(lang=lang)
            iw, ih = Image.open(p).size
            bw, bh = Inches(12.1), Inches(4.45)
            sc = min(bw / iw, bh / ih)
            w, h = int(iw * sc), int(ih * sc)
            s.shapes.add_picture(str(p), Inches(0.6) + (bw - w) // 2, Inches(1.7), w, h)
            key(s, d["key"][lang])
            g["source"](s, d["source"][lang])
        elif k == "plan":
            s = g["new"](dark=True)
            g["title"](s, d["title"][lang], dark=True)
            for n, (h1, h2) in enumerate(d["steps"][lang]):
                y = Inches(1.6) + Inches(1.45) * n
                g["dot"](s, Inches(0.8), y + Inches(0.1), Inches(0.62), [col["HEAT"], col["QWEN"], col["ANDY"]][n], str(n + 1), size=18)
                g["text"](s, Inches(1.7), y, Inches(3.8), Inches(1.0), h1, size=20, bold=True, font=g["HEAD"], color=g["LIGHT"])
                g["text"](s, Inches(5.6), y + Inches(0.05), Inches(7.1), Inches(1.2), h2, size=16, color="C9CED3")
            key(s, d["key"][lang], dark=True)
        s.notes_slide.notes_text_frame.text = d["say"][lang]
    cp = g["prs"].core_properties          # riêng tư §15.5d: không để tên thư viện / máy trong metadata
    cp.author = cp.last_modified_by = ""       # không tên / công ty trong metadata (Andy #1405)
    cp.title, cp.comments, cp.subject, cp.keywords = S[0]["title"][lang], "", "", ""
    g["prs"].save(OUTS[lang])
    print("->", OUTS[lang], len(g["prs"].slides), "slides")


for lang in ("en", "vi"):
    build(lang)
