"""Trich chu docx theo dung thu tu (doan + bang) -> md (chi doc tep goc)."""
import sys
import docx
from docx.table import Table
from docx.text.paragraph import Paragraph

src, out = sys.argv[1], sys.argv[2]
d = docx.Document(src)
lines = []
for el in d.element.body.iterchildren():
    tag = el.tag.split('}')[1]
    if tag == 'p':
        p = Paragraph(el, d)
        t = p.text.strip()
        if not t:
            continue
        st = p.style.name
        if st.startswith('Heading'):
            lv = ''.join(ch for ch in st if ch.isdigit()) or '1'
            lines.append('#' * (int(lv) + 1) + ' ' + t)
        elif st == 'Title':
            lines.append('# ' + t)
        elif 'List' in st:
            lines.append('- ' + t)
        else:
            lines.append(t)
    elif tag == 'tbl':
        tb = Table(el, d)
        for i, r in enumerate(tb.rows):
            cells = [c.text.replace('\n', ' / ').strip() for c in r.cells]
            lines.append('| ' + ' | '.join(cells) + ' |')
            if i == 0:
                lines.append('|' + '---|' * len(cells))
        lines.append('')
open(out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('ghi', out, len(lines))
