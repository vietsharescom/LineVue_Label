# EXP-054 — bang so chu prompt (sinh tu nguyen van, truoc khi goi API)

| Nhanh | prompt_hash | config_hash | so doan |
|---|---|---|---|
| P0 | `7c3c5b4309b3` | `074f0433806d` | 1 |
| P0-MR | `4b6590533abe` | `432c42bbc548` | 1 |
| P1 | `bdb6d4da5c2e` | `fbc655819bec` | 1 |
| P1-NW | `05f548a38ac1` | `1c914de9cf12` | 1 |
| P1v2 | `9a1b4f40a23e` | `d743354487ea` | 1 |
| P-Andy | `5919969bd8b0` | `edbb09d07395` | 1 |
| T4-P1 | `bdb6d4da5c2e` | `51c7d11e2dcd` | 4 |

## P0 → P0-MR — chi cum "may need repair"

1 doan khac:

- **replace**: `cable that may need repair.` → `cable.`

## P1 → P1-NW — chi chu "Natural wear"

1 doan khac:

- **replace**: `Natural wear, light` → `Light`

## P0 → P1 — domain + mo ta loi + cau bong + bo "may need repair" (GOP — W6)

4 doan khac:

- **insert**: `` → `installed overhead power-line cable, good quality when installed and inspected over its service life outdoors. Defects come from aging in the field, in two grou`
- **replace**: `inspection image of an` → `installed`
- **replace**: `(stranded conductor).` → `in service.`
- **replace**: `that may need repair.` → `strands. Natural wear, light reflections, shadows and tree shade on the cable are NOT defects.`

## P1-NW → P1v2 — 3 y them: ke ca vet nho / vi du lop / liet ke tung vet (GOP)

10 doan khac:

- **delete**: `installed overhead power-line cable, good quality when installed and inspected over its service life outdoors. Defects come from aging in the field, in two grou` → ``
- **insert**: `` → `an inspection image of`
- **replace**: `in service.` → `(stranded conductor).`
- **replace**: `defect` → `visible defect, deterioration, contamination, discoloration, structural damage, or abnormal condition`
- **insert**: `` → `strands, including small, thin or light ones — for example black mold or dirt streaks along strands, stains or oxidation, paint, glue or tape on the cable, scra`
- **replace**: `Light reflections, shadows` → `Images usually contain several defects: list each one separately, do not merge separate defects into one box,`
- **insert**: `` → `do not skip a defect because it looks minor. Shadows,`
- **replace**: `on the cable` → `and light reflections`
- **insert**: `` → `around the affected strands`
- **replace**: `words) describing the defect.` → `words).`

## P-Andy → P1v2 — 3 y them (cung cat ca dai thi so duoc)

4 doan khac:

- **insert**: `` → `installed`
- **replace**: `condition.` → `condition on the cable strands, including small, thin or light ones — for example black mold or dirt streaks along strands, stains or oxidation, paint, glue or `
- **insert**: `` → `around the affected strands`
- **replace**: `words) describing the defect.` → `words).`

## P1 (EXP-053) → P1 — + cau chi xet cap (CA-060) — KHONG phai ablation mot yeu to so voi EXP-053

1 doan khac:

- **insert**: `` → `Only consider the cable itself; ignore the background, clamps, bolts and support hardware.`

## Nguyen van

### P0

```text
This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every defect on the cable that may need repair. For each defect give one tight bounding box and a short name (1-3 words) describing the defect. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "<name>"}]. If there is no defect, output [].
```

### P0-MR

```text
This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every defect on the cable. For each defect give one tight bounding box and a short name (1-3 words) describing the defect. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "<name>"}]. If there is no defect, output [].
```

### P1

```text
installed overhead power-line cable, good quality when installed and inspected over its service life outdoors. Defects come from aging in the field, in two groups: (1) environment — black mold / weathering dirt, discoloration (stain, oxidation, peeling coating); shadows and tree shade are NOT defects; (2) service damage — scraping / long scratches, crushed or dented strands, loosened or separated strands, welded strands; plus foreign material attached (paint, glue, tape). Factory / lab defect types (as in Hydro CableInspect-AD) are rare. This is an installed overhead power-line cable in service. Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every defect on the cable strands. Natural wear, light reflections, shadows and tree shade on the cable are NOT defects. For each defect give one tight bounding box and a short name (1-3 words) describing the defect. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "<name>"}]. If there is no defect, output [].
```

### P1-NW

```text
installed overhead power-line cable, good quality when installed and inspected over its service life outdoors. Defects come from aging in the field, in two groups: (1) environment — black mold / weathering dirt, discoloration (stain, oxidation, peeling coating); shadows and tree shade are NOT defects; (2) service damage — scraping / long scratches, crushed or dented strands, loosened or separated strands, welded strands; plus foreign material attached (paint, glue, tape). Factory / lab defect types (as in Hydro CableInspect-AD) are rare. This is an installed overhead power-line cable in service. Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every defect on the cable strands. Light reflections, shadows and tree shade on the cable are NOT defects. For each defect give one tight bounding box and a short name (1-3 words) describing the defect. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "<name>"}]. If there is no defect, output [].
```

### P1v2

```text
This is an inspection image of an installed overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every visible defect, deterioration, contamination, discoloration, structural damage, or abnormal condition on the cable strands, including small, thin or light ones — for example black mold or dirt streaks along strands, stains or oxidation, paint, glue or tape on the cable, scratches or scraping, crushed or dented strands, loose, separated or welded strands. Images usually contain several defects: list each one separately, do not merge separate defects into one box, and do not skip a defect because it looks minor. Shadows, tree shade and light reflections are NOT defects. For each defect give one tight bounding box around the affected strands and a short name (1-3 words). Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "<name>"}]. If there is no defect, output [].
```

### P-Andy

```text
This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every visible defect, deterioration, contamination, discoloration, structural damage, or abnormal condition. Shadows, tree shade and light reflections are NOT defects. For each defect give one tight bounding box and a short name (1-3 words) describing the defect. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "<name>"}]. If there is no defect, output [].
```

### T4-P1

```text
installed overhead power-line cable, good quality when installed and inspected over its service life outdoors. Defects come from aging in the field, in two groups: (1) environment — black mold / weathering dirt, discoloration (stain, oxidation, peeling coating); shadows and tree shade are NOT defects; (2) service damage — scraping / long scratches, crushed or dented strands, loosened or separated strands, welded strands; plus foreign material attached (paint, glue, tape). Factory / lab defect types (as in Hydro CableInspect-AD) are rare. This is an installed overhead power-line cable in service. Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every defect on the cable strands. Natural wear, light reflections, shadows and tree shade on the cable are NOT defects. For each defect give one tight bounding box and a short name (1-3 words) describing the defect. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "<name>"}]. If there is no defect, output [].
```

### P1 (EXP-053)

```text
installed overhead power-line cable, good quality when installed and inspected over its service life outdoors. Defects come from aging in the field, in two groups: (1) environment — black mold / weathering dirt, discoloration (stain, oxidation, peeling coating); shadows and tree shade are NOT defects; (2) service damage — scraping / long scratches, crushed or dented strands, loosened or separated strands, welded strands; plus foreign material attached (paint, glue, tape). Factory / lab defect types (as in Hydro CableInspect-AD) are rare. This is an installed overhead power-line cable in service. Find every defect on the cable strands. Natural wear, light reflections, shadows and tree shade on the cable are NOT defects. For each defect give one tight bounding box and a short name (1-3 words) describing the defect. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "<name>"}]. If there is no defect, output [].
```
