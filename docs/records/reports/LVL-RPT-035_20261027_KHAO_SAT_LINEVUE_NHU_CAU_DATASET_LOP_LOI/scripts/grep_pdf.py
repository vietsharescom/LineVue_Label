"""Trich chu PDF tai ve (chi doc) va in cac dong quanh tu khoa ve day dan."""
import re, sys, fitz
pat = re.compile(r'(?i)(conductor|strand|bird.?cag|birdcag|corros|burn|arc(ing)? mark|flash|splice|shield wire|priority)')
for path in sys.argv[1:]:
    d = fitz.open(path)
    print('=====', path.split('\\')[-1], d.page_count, 'trang')
    hits = 0
    for i, p in enumerate(d):
        lines = [l.strip() for l in p.get_text().splitlines() if l.strip()]
        for j, l in enumerate(lines):
            if pat.search(l) and re.search(r'(?i)strand|bird|corros|burn|arc|flash|damage|broken', l):
                ctx = ' | '.join(lines[max(0, j - 1): j + 2])
                print(f'p{i + 1}: {ctx[:260]}')
                hits += 1
                if hits > 60:
                    break
        if hits > 60:
            break
