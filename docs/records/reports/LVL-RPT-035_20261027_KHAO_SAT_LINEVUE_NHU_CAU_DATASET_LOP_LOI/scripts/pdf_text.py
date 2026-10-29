"""Trich chu PDF goc REF-004 -> txt trong scratchpad (chi doc)."""
import sys, fitz, pathlib
G = pathlib.Path('D:/LineVue_Label/docs/records/references/LVL-REF-004/goc')
OUT = pathlib.Path(sys.argv[1])
for name in ['01_CableInspect-AD_arXiv2409.20353.pdf', 'Pictures/20260727_LV_LineVue8PG_Brochure_Web.pdf',
             '05_Kinectrics_OHL_condition_brochure_letter.pdf', '10_Review_DL_power_line_inspection_arXiv2502.07826.pdf',
             '2311.01619v2.pdf', '11_Review_vision_inspection_power_lines_arXiv2003.09802.pdf']:
    d = fitz.open(G / name)
    t = '\n'.join(f'=== p{i+1}\n' + p.get_text() for i, p in enumerate(d))
    (OUT / (pathlib.Path(name).stem + '.txt')).write_text(t, encoding='utf-8')
    print(name, d.page_count, len(t))
