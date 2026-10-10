# LINEAGE.md — ISO Framework Version Family
# Chọn đúng version cho project của bạn
# ============================================================================

## FAMILY TREE

```
ISO_EU_CA (D:\ISO_framework)          ← BASE STANDARD — EU + Canada
│   Standard: ISO 42001 + EU AI Act 2024 + GDPR + PIPEDA
│   Dùng khi: Product EU/Canada cần highest compliance tier
│   Regulatory: Health Canada, GDPR Article 35, EU AI Act Annex IV
│   Created: 2026-05-31 (original)
│
├── ISO_VN (D:\ISO_VN)                ← VIETNAM FORK
│       Standard: ISO 42001 + Luật ATTT 2018 + NĐ13/2023
│       Dùng khi: Product thị trường Việt Nam
│       Regulatory: Bộ Y Tế, Cục ATTT, NĐ13/2023/NĐ-CP
│       Created: 2026-05-31
│
└── ISO_CA (D:\ISO_CA)                ← CANADA FORK
        Standard: ISO 42001 + PIPEDA + Health Canada
        Dùng khi: Andy's Canadian businesses (restaurant, nail, healthcare, retail)
        Regulatory: PIPEDA, PHIPA/PIPA/HIA (provincial health), Quebec Law 25
        Note: EU AI Act REMOVED — AIDA not yet in force
        Created: 2026-05-31
```

---

## CHỌN VERSION NÀO?

| Sản phẩm / Thị trường | Version |
|---|---|
| Product EU, cần CE marking, GDPR full | **ISO_EU_CA** (D:\ISO_framework) |
| Y tế / Nhà hàng / Nail ở Việt Nam | **ISO_VN** (D:\ISO_VN) |
| Canada: nhà hàng, nail, clinic, retail | **ISO_CA** (D:\ISO_CA) |
| Bilingual CA + VN (Andy's business) | **ISO_CA** cho Canada side |

---

## ĐIỀU GIỐNG NHAU (mọi version)

- Pipeline FROZEN: L0→L10
- Human authorship: AI không tự lưu output
- P1–P7 principles (CONSTITUTION.md)
- 100% tests trước commit
- FID workflow cho major features
- Audit logging per stage
- Professional term integrity

## SO SÁNH 3 VERSIONS

| | ISO_EU_CA | ISO_VN | ISO_CA |
|---|---|---|---|
| AI Law | EU AI Act 2024 (active) | Tham khảo EU | AIDA (chưa có hiệu lực) |
| Privacy | GDPR + PIPEDA | NĐ13/2023 | PIPEDA + Quebec Law 25 |
| Health | EU MDR + Health Canada | Bộ Y Tế + TT21/2019 | Health Canada SaMD |
| PII | SIN, OHIP, EU ID | CCCD, BHYT, SĐT VN | SIN, OHIP/BC/AB health card |
| FID workflow | Mandatory mọi thay đổi | Major only | Major only |
| Documentation | Full Clause 4-10 | Simplified | Simplified |
| Overhead | Cao nhất | Thấp | Thấp-Trung |
| Language | English | Vietnamese + English | English + French (QC) |

---

## SYNC POLICY
Khi ISO_EU_CA cập nhật CONSTITUTION.md (P1–P7):
  → Merge P1–P7 changes vào ISO_VN và ISO_CA thủ công
  → Domain-specific sections (luật pháp, PII patterns) KHÔNG sync — giữ riêng

*LINEAGE v1.1 | Updated: 2026-05-31 | Owner: Andy Phan (Viet)*
*Added: ISO_CA (Canada fork)*
