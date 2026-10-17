# CHANGELOG -- LineVue_Label (LVL)
# ISO/IEC 42001:2023 | Khoi tao: 2026-10-10

## [Unreleased]
- 2026-10-17: SES-20261017-01 — AIMS v2.2 DRAFT (E7-E9 noi luu bao cao) + check_docs E7/E8; EXP-012 v1.3 DONE, EXP-014 v1.1 DONE (Qwen khong lop), EXP-013 chay xong, EXP-015 v0.1 DRAFT; RPT-011 v0.9 (bang theo quy trinh, Key finding, Design note; CA-016/017); RPT-012 v0.1 (dataset LineVue + pipeline de xuat + ke hoach) + CONS-024 v0.1 request (Word); 3 nguon Andy moi [CT-017, CT-020..023, LVL-37, LVL-48]
- 2026-10-12: SES-05 — FID-009 v1.0 APPROVED (LVL-CONS-016..019, S6/S7/S8 Andy); FID-004 v1.0, FID-003 v2.0, FID-005 v2.0 APPROVED; licence SAM 3 hydro_sim; code split/project/store/gold/score_mask/decide/masks/hydro_sim/hydro_gold + 118 test; run_exp log rieng tung luot (CA-010); LVL-RPT-004 v0.4 (§2.3), LVL-RPT-005 v1.0 ke hoach thu nghiem, LVL-RPT-006 phan tich nhan Hydro D4, LVL-REF-002 doc nhan Hydro/Auto_Label; EXP-001 DONE v1.3; phep chia hydro_sim v3; du lieu Hydro chep du; CA-009..011; LVL-SES-20261011-05 [CT-014, CT-016, CT-017, PA-017, LVL-37, LVL-48, LVL-62]
- 2026-10-11: FID-003 v1.0 APPROVED -> v1.2 DRAFT; FID-004 v0.8 (LVL-CONS-013..015 Pilot / Grok / GPT; Sam3TrackerModel, box + diem, segmenter linh dong, OBB bat buoc); FID-005 v1.1 DRAFT; FID-009 v0.4 moi (chia du lieu 2 buoc, theo mien); LVL-RPT-004 v0.1-v0.3 (luu do du an); quyet dinh 21-31; CA-006..008; LVL-SES-20261011-04, LVL-DAY-20261011 [CT-011, LVL-36, LVL-37, LVL-38, LVL-48, LVL-62, LVL-63]
- 2026-10-11: FID-002 v1.0 + FID-005 v1.0 APPROVED; FID-001 v2.0 (T3 moi, CA-005); FID-003 v0.4 (D1-D5, ADD-05 duyet), FID-004 v0.1 (SAM 3, licence); SOFTWARE_ARCHITECTURE v0.2; LVL-CONS-001..012 (Pilot / GPT / Grok); LVL-RPT-003 Gantt; EXP-001 v1.2 (A); quyet dinh 17-20; LVL-SES-20261011-03 [CT-011, LVL-35, LVL-38, LVL-48]
- 2026-10-11: LVL-FID-001 + LVL-EXP-001 v1.0 APPROVED (Qwen zero-shot tung lop, Hydro mo phong, gold G-579 + G-can; GPT -> Qwen + RF-DETR / YOLO lam moc); quyet dinh 13a (lam ngay), 15, 16; code moi src/lvl/ (data, score, stored, bench, vlm_run, figs) + tests/test_lvl_score.py; B0 chep 804 khung + du doan da luu; T1 hieu chuan dat; LVL-DS-001 + goi chia dung chung zip (data/share); LVL-RPT-002 khao sat Auto_Label + phan thieu Qwen; AIMS §6 dang ky src/ + test [CT-011, LVL-60]
- 2026-10-11: LVL-RPT-001 v0.1 DRAFT luu do pipeline end-to-end + Word VI (7 trang) / EN (8 trang, 12 cau hoi lam ro + de xuat); quyet dinh 14 + CT-011 khao sat Auto_Label + ho Qwen (desktop); LVL-SES-20261011-02 [LVL-28]
- 2026-10-11: SRS v0.3 DRAFT; AIMS_MANUAL v2.1 DRAFT §11c hai may (desktop/laptop) dong bo GitHub + Jira; .gitattributes LF (commit c59dec2) [PA-008, PA-009, LVL-28]
- 2026-10-11: LAM LAI SACH TU DAU (Andy): xoa 14 tep thiet ke tu du an cu (moc git 3947906); SRS v0.1 + SOFTWARE_ARCHITECTURE v0.1 viet moi chi tu docs/records/source (3 slide James); nguon 20261011_andy_yeu_cau.md; AIMS_MANUAL v2.0 DRAFT; check_docs ma SRS dang chung; Jira theo SRS moi [CA-004]
- 2026-10-11: LVL-REF-001 Qwen3-VL model card (Apache-2.0, cỡ chạy RTX 2060) [CT-002]; LVL-FID-001 v0.2 (Q-03 shape_group theo CLM-163/184/281) [CT-001]
- 2026-10-11: LVL-FID-001 v0.1 DRAFT hop dong lop + cau hinh du an Hydro (chi cau hinh, 7 lop doc tu du lieu goc) [CT-001]; Jira: Epic LVL-5..11, issue LVL-12..18, sprint LVL Sprint 1 [CT-005]; LVL-SES-20261010-03
- 2026-10-10: SRS v1.0 + AIMS_MANUAL v1.10 APPROVED (commit ba0b7e1) [PA-001]
- 2026-10-10: CT-006 template ISO tinh gon tach tu LVL -> D:\ISO_lean_template v1.0 (project/ + TEMPLATE_FILES.txt + sync_template.py new/pull/check + test du an mau) [CT-006]
- 2026-10-10: AIMS_MANUAL v1.10 §8.4: cho ghi thu muc tam Claude (CA-001), chan commit nhan ca git -C .. commit, bo "if" (CA-002) [CT-004]
- 2026-10-10: CT-004 dong: hook 4/4 chay that; hook_guard CA-001 + CA-002, test 18 passed; CLAUDE.md bay BOM; CAL_REFERENCES v1.1 @3478f70 (commit 3715774) [CT-004]
- 2026-10-10: AIMS_MANUAL v1.9 §14 Jira (nguon duy nhat cho tien do, J1-J7, thu 2 tuan); PROJECT_STATUS ban giao; LVL-SES-20261010-02
- 2026-10-10: Bao cao phien / ngay: chuan song (PROJECT_STATUS) + bat bien (moi phien 1 tep), thu muc thang sessions/YYYY-MM, daily/YYYY-MM (AIMS_MANUAL v1.8); check_docs kiem thang khop ngay
- 2026-10-10: AIMS_MANUAL v1.7 §13 luu tru: thi nghiem 1 ma 1 thu muc experiments/LVL-EXP-.../ (README ke hoach+ket qua, config, RUN_INFO tu sinh, results, figs, docx), runs/ ngoai git; scripts/run_exp.py (tu choi khi chua APPROVED, tu ghi RUN_INFO); the dataset LVL-DS, tham khao LVL-REF, cua vao _inbox/; mau EXP/DS/REF; check_docs kiem thu muc thi nghiem + so ket qua trong INDEX; bo docs/records/experiments + exp_data
- 2026-10-10: Quy dinh tu van kiem cheo (AIMS_MANUAL v1.6 §12, luat C1-C6): 1 tep chinh LVL-CONS-NNN + thu muc nguyen van, mau CONS_TEMPLATE.md, thu muc docs/records/consultations/; consultation/261007_NEWPIPELINE.md -> source/ (NAME_MAP); check_docs kiem CONS; 12 passed
- 2026-10-10: Co che nhac + chan chong AI quen (AIMS_MANUAL v1.4 §8): the nhac 5 lop 1 noi; .claude/settings.json hook SessionStart (ca khi compact) + UserPromptSubmit (1 dong nhac) + PreToolUse chan ghi ngoai du an + chan commit/push khi pytest do; scripts/session_digest.py, scripts/hook_guard.py, tests/test_hooks.py; check_docs mo rong (loai ho so, mo coi, COPY_MANIFEST, fig, INDEX) — 10 passed
- 2026-10-10: Bo ISO tinh gon: docs/iso/AIMS_MANUAL.md v1.3 (thay AI_ASSISTANT_CONTROL + quy dinh trong CLAUDE.md); CLAUDE.md chi con con tro; ho so theo loai (sessions/daily/experiments/reports/decisions/meetings/sent), NAME_MAP, SENT_LOG, INDEX; scripts/check_docs.py + tests/test_check_docs.py; xoa phan template con lai (src/tests/config/.vscode) [AIMS_MANUAL]
- 2026-10-10: Xoa dong co agent LLM cua template (src/pipeline, adapters, core orchestrator..., traceability, validation, prompts, config/pipeline|schemas|contracts) + test lien quan; giu governance/audit/documents/reporting/risk; 94 passed
- 2026-10-10: Xoa docs/_template_iso/ (54 tep template ISO khong dung: cl01..cl10, root_files, scripts) — Andy: khong dung thi xoa; template goc o D:\ISO_framework tag iso-framework-v1.1
- 2026-10-10: Doi ten theo ISO (Andy: chi can 1 theo iso, bo ten de bai): docs/iso/DE_BAI.md -> SRS.md, KIEN_TRUC.md -> SOFTWARE_ARCHITECTURE.md; sua moi lien ket
- 2026-10-10: Xoa PROJECT_INFO_FORM.md (Andy: bo di) — noi dung da vao docs/iso/DE_BAI.md; chi con 1 de bai
- 2026-10-10: Rut gon tai lieu nen (Andy ok): BRS + SRS + RTM -> docs/iso/DE_BAI.md; SOFTWARE_ARCHITECTURE + SOFTWARE_DESIGN -> docs/iso/KIEN_TRUC.md; AI_ASSISTANT_CONTROL -> CLAUDE.md; xoa 6 tep da gop; sua lien ket README / CLAUDE.md / PROJECT_STATUS / end / note / FID_TEMPLATE
- 2026-10-10: To chuc lai theo khuon D:\Euka_Email_Intelligence (Andy: ISO don gian, de bai la cot loi): docs/iso/ (BRS = de bai, SRS theo tang, SAD, SDD khung, RTM STUB, AI_ASSISTANT_CONTROL, CAL_REFERENCES, fig/); docs/records/ (source, cal_inputs, consultation, COPY_MANIFEST); PROJECT_STATUS.md gop LATEST_SESSION + PENDING; cl01..cl10 -> docs/_template_iso/ (tham khao); .gitignore: docs/records vao git; bo huong PROJECT_KICKOFF
- 2026-10-10: PROJECT_KICKOFF.md v0.1 DRAFT (S1-S9 dien tu slide James + scope James 16/09 + CAL-RPT-023/024/025 + quet web Qwen3-VL / SAM 3.1); S10 cho Andy ky

## [2026-10-10] -- INIT
- Khoi tao project tu ISO_framework template (tag iso-framework-v1.1, 6fa186f) bang New-ISOProject.ps1
- Don: venv/ (ban chep hong duong dan), __pycache__, .pytest_cache, 2 nhat ky phien cua template
- Chep ho so tu CAL @ 8fc60d7 (17 tep, docs/cl04_context/COPY_MANIFEST.md)
- Moi: CLAUDE.md (LVL), CAL_REFERENCES.md, LATEST_SESSION.md, PENDING.md, README.md, .claude/commands start / note / end
- PROJECT_INFO_FORM.md: nhap Claude dien san (cho Andy xac nhan)
- RISK_REGISTER R-P01..R-P05; EXCLUSIONS: A.8.2 ap dung, engine LLM template khong dung cho gan nhan
- .gitignore: data/, models/, experiments/ ngoai git; PENDING + LVL-SES vao git
