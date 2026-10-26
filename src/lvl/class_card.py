"""Class Card 2 tang (LVL-FID-016 v1.0, QD 54 / 56): kiem schema entry ontology nganh + Class Card du an, vong doi
candidate -> provisional -> approved -> deprecated, quy tac phien ban (§3.4), chan nguon `internal_only` (Hydro) trong du an khach,
doc tuong thich nguoc FID-002 (`type` -> `localization_prompt_type`), bo phieu loi vat ly (§3.6, nguong 0,6 — EXP-035 P1).
Chi kiem / tinh, khong goi model; ngoai le duy nhat `record_card_event` ghi su kien taxonomy vao so StateLog (FID-008 §3.7).
@req SRS-CS-001 SRS-CS-012"""
import re
from collections import defaultdict

STATUSES = ("candidate", "provisional", "approved", "deprecated")
TRANSITIONS = {("candidate", "provisional"), ("provisional", "approved"), ("candidate", "deprecated"),
               ("provisional", "deprecated"), ("approved", "deprecated")}
# muc tham quyen (§1, QD 56 cau 2): project_owner duoc provisional, KHONG duoc approved
AUTHORITY = ("claude_draft", "project_owner", "technical_expert", "customer_acceptance")
PROVISIONAL_BY = {"project_owner", "technical_expert", "customer_acceptance"}
APPROVE_TECH_BY = {"technical_expert"}
APPROVE_ACCEPT_BY = {"customer_acceptance"}
VOCAB_RELATIONS = {"preferred_term", "exact_synonym", "related_term", "broader", "narrower", "ambiguous_term", "forbidden_term",
                   "customer_specific_term"}
SOURCE_RE = re.compile(r"^(standard|expert|taxonomy|llm|claude_draft|customer)(:.+)?$")
ACCEPTANCE_STATES = ("acceptable", "nonconforming", "uncertain")
LOCALIZATION_TYPES = ("box", "point")
ID_RE = re.compile(r"^[a-z0-9_-]+$")
ONTO_ID_RE = re.compile(r"^[A-Z0-9][A-Z0-9-]*$")
VOTE_THRESHOLD = 0.6                       # QD 56 (2): ti le phieu lop dau >= 0,6 -> gan, nguoc lai `uncertain`

ENTRY_REQUIRED = ("onto_id", "canonical_name", "physical_definition", "inclusion_criteria", "exclusion_criteria", "vocabulary",
                  "source", "source_license", "technical_review", "status")
CARD_REQUIRED = ("class_id", "name", "onto_id", "status", "localization_prompt_type", "definition_version", "prompt_version",
                 "acceptance_rule")
# §3.4: nhom truong -> (phien ban phai tang, hau qua)
VERSION_RULES = (
    (("name", "human_description"), None, "metadata — khong hau qua"),
    (("customer_terms",), None, "tu vung — khong hau qua"),
    (("anchors",), "anchor_set_version", "danh gia lai goi y lop (FID-015) tren gold; khong cold start dinh vi"),
    (("text_model_prompts",), "prompt_version", "benchmark lai model doc chu do"),
    (("localization_prompt", "localization_prompt_type"), "prompt_version", "cold start lai phan dinh vi (cong good enough)"),
    (("definition_overrides", "onto_id"), "definition_version", "cold start lai lop + xac dinh nhan cu can ra"),
    (("acceptance_rule",), "acceptance_version", "ra lai tang chap nhan cua nhan cu; tang hien tuong giu"),
)


class CardError(ValueError):
    pass


def _src_ok(s):
    return isinstance(s, str) and bool(SOURCE_RE.match(s))


def validate_entry(e):
    """Entry ontology nganh (§3.2a). Tra danh sach loi (rong = hop le)."""
    errs = [f"thieu {k}" for k in ENTRY_REQUIRED if k not in e]
    if errs:
        return errs
    if not ONTO_ID_RE.match(str(e["onto_id"])):
        errs.append(f"onto_id sai mau: {e['onto_id']!r}")
    if e["status"] not in STATUSES:
        errs.append(f"status la {e['status']!r}")
    for v in e["vocabulary"]:
        if v.get("relation") not in VOCAB_RELATIONS:
            errs.append(f"quan he tu vung sai: {v}")
        if not v.get("term"):
            errs.append(f"tu vung thieu term: {v}")
        if v.get("relation") == "exact_synonym" and not v.get("reviewed_by"):
            errs.append(f"exact_synonym '{v.get('term')}' chua nguoi duyet (N6) — dung related_term khi chua chac")
    srcs = e["source"] if isinstance(e["source"], list) else [e["source"]]
    errs += [f"source sai: {s!r}" for s in srcs if not _src_ok(s)]
    tr = e["technical_review"] or {}
    if e["status"] == "approved" and not (tr.get("status") == "approved" and tr.get("authority_level") in APPROVE_TECH_BY):
        errs.append("approved can technical_review boi technical_expert (N3)")
    return errs


def localization_type(card):
    """Doc tuong thich nguoc FID-002: `type` cu -> `localization_prompt_type`. Tra (gia tri, canh bao | None)."""
    if "localization_prompt_type" in card:
        return card["localization_prompt_type"], None
    if "type" in card:
        return card["type"], "truong `type` cu (FID-002) doc thanh `localization_prompt_type` — doi ten khi sua the"
    return None, None


def validate_card(card, onto_ids=(), customer_project=True):
    """Class Card du an (§3.3). Tra (loi, canh bao)."""
    c = dict(card)
    lt, warn = localization_type(c)
    warns = [warn] if warn else []
    if lt is not None:
        c["localization_prompt_type"] = lt
    errs = [f"thieu {k}" for k in CARD_REQUIRED if k not in c]
    if errs:
        return errs, warns
    if not ID_RE.match(str(c["class_id"])):
        errs.append(f"class_id sai mau: {c['class_id']!r}")
    if c["onto_id"] != "customer_specific" and c["onto_id"] not in set(onto_ids):
        errs.append(f"onto_id {c['onto_id']!r} khong co trong ontology")
    if c["status"] not in STATUSES:
        errs.append(f"status la {c['status']!r}")
    if c["localization_prompt_type"] not in LOCALIZATION_TYPES:
        errs.append(f"localization_prompt_type la {c['localization_prompt_type']!r}")
    for s in c.get("acceptance_states", ACCEPTANCE_STATES):
        if s not in ACCEPTANCE_STATES:
            errs.append(f"trang thai chap nhan la {s!r} (D5: chi {ACCEPTANCE_STATES})")
    anchors = c.get("anchors") or []
    units = defaultdict(int)
    for a in anchors:
        for k in ("anchor_id", "unit", "source_license"):
            if not a.get(k):
                errs.append(f"anchor thieu {k}: {a.get('anchor_id')}")
        if customer_project and a.get("source_license") == "internal_only":
            errs.append(f"anchor {a.get('anchor_id')} nguon internal_only (Hydro) trong du an khach (N7)")
        units[a.get("unit")] += 1
    if any(n > 1 for n in units.values()) and len(anchors) <= 5:
        warns.append("bo anchors khoi dau co 2 anchor cung mot loi vat ly (D6: moi anchor mot loi khac)")
    neg = {a.get("anchor_id") for a in c.get("negative_examples") or []}
    both = neg & {a.get("anchor_id") for a in anchors}
    if both:
        errs.append(f"anchor am nam trong anchors duong: {sorted(both)[:3]} (T9)")
    if c["status"] == "approved":
        ta = c.get("technical_approval") or {}
        if ta.get("authority_level") not in APPROVE_TECH_BY:
            errs.append("approved can technical_approval boi technical_expert (N3)")
        if c["acceptance_rule"] != "unknown" and (c.get("acceptance_approval") or {}).get("authority_level") not in APPROVE_ACCEPT_BY:
            errs.append("acceptance_rule da dat can acceptance_approval boi customer_acceptance (M14)")
    if c["acceptance_rule"] not in ("unknown", None) and not c.get("acceptance_rule_source"):
        errs.append("acceptance_rule khac unknown phai co acceptance_rule_source (khong suy tu anh / ten)")
    return errs, warns


def check_transition(old_status, new_status, by_level):
    """Vong doi §3.4. Loi -> CardError. Cam tu len approved (model nhat quan / nguoi khong chuyen dong y voi AI)."""
    if (old_status, new_status) not in TRANSITIONS:
        raise CardError(f"chuyen {old_status} -> {new_status} khong hop le")
    if by_level not in AUTHORITY:
        raise CardError(f"muc tham quyen la {by_level!r}")
    if new_status == "provisional" and by_level not in PROVISIONAL_BY:
        raise CardError(f"{by_level} khong duoc dua len provisional")
    if new_status == "approved" and by_level not in APPROVE_TECH_BY:
        raise CardError(f"{by_level} khong duoc approved — can technical_expert (N3)")
    return True


def classify_change(old, new):
    """So 2 phien ban the -> [(truong, phien ban phai tang | None, hau qua)] theo §3.4."""
    out = []
    for fields, ver, why in VERSION_RULES:
        for f in fields:
            if old.get(f) != new.get(f):
                out.append((f, ver, why))
    return out


def _bumped(a, b):
    """So nguyen -> phai tang; gia tri khac (vd sha256 bo anchors) -> phai doi va khong rong."""
    if b is None:
        return False
    if isinstance(a, int) and isinstance(b, int):
        return b > a
    return b != a


def check_versions(old, new):
    """Moi thay doi phai tang dung phien ban (§3.4). Tra danh sach loi."""
    errs = {f"doi {f} nhung {ver} khong tang ({old.get(ver)!r} -> {new.get(ver)!r})"
            for f, ver, _ in classify_change(old, new) if ver and not _bumped(old.get(ver), new.get(ver))}
    return sorted(errs)


def check_ids(cards, history=()):
    """class_id khong trung; ID da dung (lich su) khong tai su dung cho onto_id khac (T16)."""
    errs, seen = [], {}
    for c in cards:
        k = c["class_id"]
        if k in seen:
            errs.append(f"class_id trung: {k}")
        seen[k] = c.get("onto_id")
    for h in history:
        if h["class_id"] in seen and seen[h["class_id"]] != h.get("onto_id"):
            errs.append(f"class_id {h['class_id']} da dung cho {h.get('onto_id')} — khong tai su dung cho {seen[h['class_id']]}")
    return errs


def vote_physical_defect(labels, weights=None, threshold=VOTE_THRESHOLD):
    """§3.6 / D2: phieu top-1 cac khung cua MOT loi vat ly. Ti le lop dau >= nguong va khong hoa -> lop; nguoc lai None (`uncertain`)
    — khong ep da so. Tra (lop | None, ti le lop dau)."""
    if not labels:
        raise CardError("khong co khung")
    w = weights or [1.0] * len(labels)
    cnt = defaultdict(float)
    for l, x in zip(labels, w):
        cnt[l] += x
    tot = sum(cnt.values())
    best = max(cnt.values())
    tied = [l for l, v in cnt.items() if v == best]
    share = best / tot
    return (tied[0] if len(tied) == 1 and share >= threshold - 1e-12 else None), share


# ----------------------------------------------------------------------------- FID-008 v1.0 §3.7: cong bang chung + su kien
MIN_POSITIVES, MAX_POSITIVES, MIN_HARD_NEG = 3, 5, 1          # PA-015 (Andy 2026-10-12): 3-5 duong / 1-3 am kho tu TRAIN
CARD_EVENTS = ("CLASS_CARD_CREATED", "CLASS_CARD_PROVISIONAL", "CLASS_CARD_APPROVED", "CLASS_CARD_RENAMED",
               "CLASS_CARD_DEPRECATED", "ALIAS_ADDED", "ONTOLOGY_UPDATED")
_TO_EVENT = {"provisional": "CLASS_CARD_PROVISIONAL", "approved": "CLASS_CARD_APPROVED", "deprecated": "CLASS_CARD_DEPRECATED"}


def check_evidence(old_status, new_status, card, onto_ids=(), customer_project=True):
    """Cong BANG CHUNG (bo sung cho check_transition = cong tham quyen). Tra danh sach loi (rong = du)."""
    errs = []
    if new_status == "provisional":
        if not (card.get("inclusion_criteria") or card.get("definition_overrides") or card.get("human_description")):
            errs.append("thieu dinh nghia chu (bao gom / loai tru)")
        n_pos, n_neg = len(card.get("anchors") or []), len(card.get("negative_examples") or [])
        if n_pos < MIN_POSITIVES:
            errs.append(f"anh duong {n_pos} < {MIN_POSITIVES} (PA-015)")
        if n_neg < MIN_HARD_NEG:
            errs.append(f"anh am kho {n_neg} < {MIN_HARD_NEG} (PA-015)")
    if new_status == "approved":
        e, _ = validate_card(dict(card, status="approved"), onto_ids, customer_project)
        errs += e
        if not card.get("customer_terms") and not card.get("vocabulary"):
            errs.append("thieu tu vung / alias da duyet")
        if len(card.get("anchors") or []) < MIN_POSITIVES:
            errs.append("thieu bo anchors (FID-015)")
    return errs


def record_card_event(statelog, kind, card, by, authority_level, reason, *, old=None, cluster_id=None, onto_ids=(),
                      customer_project=True):
    """Ghi su kien taxonomy vao CUNG so FID-002 (chuoi hash). Chuyen vong doi: kiem tham quyen + bang chung truoc, sai -> CardError."""
    if kind not in CARD_EVENTS:
        raise CardError(f"loai su kien la {kind!r}")
    if not str(by or "").strip() or not str(reason or "").strip():
        raise CardError("su kien Class Card can ten nguoi + ly do")
    if authority_level not in AUTHORITY:
        raise CardError(f"muc tham quyen la {authority_level!r}")
    if kind in _TO_EVENT.values():
        if old is None:
            raise CardError(f"{kind} can the cu")
        new_status = next(s for s, k in _TO_EVENT.items() if k == kind)
        check_transition(old["status"], new_status, authority_level)
        errs = check_evidence(old["status"], new_status, card, onto_ids, customer_project)
        if errs:
            raise CardError(f"thieu bang chung {old['status']} -> {new_status}: {errs}")
    if kind == "CLASS_CARD_RENAMED" and old is not None:
        errs = check_versions(old, card)
        if errs:
            raise CardError(f"doi ten / dinh nghia sai phien ban: {errs}")
    import hashlib
    import json
    h = hashlib.sha256(json.dumps(card, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()
    # class_id = None: su kien taxonomy KHONG phai chuyen trang thai lop FID-002 (StateLog.state doc moi su kien co class_id)
    return statelog._append({"class_id": None, "definition_version": None, "card_class_id": card.get("class_id"),
                             "card_definition_version": card.get("definition_version"),
                             "from": None, "to": kind, "kind": kind, "origin": "pipeline", "by": by,
                             "authority_level": authority_level, "reason": reason, "onto_id": card.get("onto_id"),
                             "cluster_id": cluster_id, "card_status": card.get("status"), "card_sha256": h,
                             "old_card_sha256": None if old is None else hashlib.sha256(
                                 json.dumps(old, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()})


# ----------------------------------------------------------------------------- FID-018 v1.2 §2: quy ten tu do -> class_id
AMBIGUOUS_DEFAULT = ("gouge", "abrasion", "scratch", "damage", "defect", "wear", "mark")   # FID-018 §2 / §6 vi du; yaml `class_card.ambiguous_terms` ghi de


def _sing(w):
    """So nhieu tieng Anh don gian: scratches -> scratch, dents -> dent; giu 'ss' (abrasion khong doi)."""
    if len(w) > 4 and w.endswith(("ches", "shes", "xes", "sses")):
        return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def _norm(t):
    t = re.sub(r"[^a-z0-9 ]+", " ", str(t).lower()).strip()
    return " ".join(_sing(w) for w in t.split())


def normalize_name(text, classes, non_defect=(), ambiguous=AMBIGUOUS_DEFAULT):
    """Ten tu do (vd tu GPT) -> (trang thai, class_id | None). Bon trang thai:
      `matched` (alias / ten / class_id mot nghia) · `needs_visual_classification` (khop >= 2 lop, hoac chi la tu mo ho) ·
      `other_flag` (khong khop — gan `other` + co nguoi duyet) · `non_defect` (khop lop khong phai loi, vd shadow).
    Khop ca cum (uu tien) roi theo tu nguyen ven trong cau; hoa / thuong + so nhieu don gian khong anh huong."""
    q = _norm(text)
    if not q:
        return "other_flag", "other"
    terms = {}
    for c in list(classes) + list(non_defect):
        for a in [c["class_id"].replace("_", " "), c.get("name", "")] + list(c.get("aliases") or []):
            if a:
                terms.setdefault(_norm(a), set()).add(c["class_id"])
    nd = {c["class_id"] for c in non_defect}
    hit = terms.get(q)
    if hit is None:
        hit = set()
        for t, cs in terms.items():
            if re.search(rf"(^| ){re.escape(t)}( |$)", q):
                hit |= cs
    if len(hit) == 1:
        cid = next(iter(hit))
        return ("non_defect" if cid in nd else "matched"), cid
    if len(hit) >= 2:
        return "needs_visual_classification", None
    if any(re.search(rf"(^| ){re.escape(_norm(a))}( |$)", q) for a in ambiguous):
        return "needs_visual_classification", None
    return "other_flag", "other"


def deliverable(card) -> bool:
    """Nhan GIAO KHACH chi tu Class Card `approved`; `provisional` chi pilot noi bo ('taxonomy tam')."""
    return card.get("status") == "approved"


__all__ = ["STATUSES", "AUTHORITY", "VOTE_THRESHOLD", "ACCEPTANCE_STATES", "CardError", "validate_entry", "validate_card",
           "localization_type", "check_transition", "classify_change", "check_versions", "check_ids", "vote_physical_defect",
           "CARD_EVENTS", "check_evidence", "record_card_event", "deliverable", "AMBIGUOUS_DEFAULT", "normalize_name"]
