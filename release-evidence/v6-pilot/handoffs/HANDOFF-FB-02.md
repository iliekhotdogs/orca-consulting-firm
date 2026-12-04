# Handoff FB-02

- **Workstream / Task ID:** `FB-02`
- **From:** `Scout (claude)`
- **Applicable AC IDs:** `AC-03`
- **Status:** `COMPLETE`

## 1. Output Files Produced
- `artifacts/preset-sources.md` — Cited Tabata (20/10/8) and Long intervals (60/75/8) presets, with protocol traces and adaptations.

## 2. Result and revision
Documented both default presets from their primary-study abstracts. Tabata 1996 gives "seven to eight sets of 20-s exercise ... with a 10-s rest"; Little 2010 gives "8–12 × 60 s intervals ... separated by 75 s of recovery". Preset rounds 8 sit inside both ranges, and intensity is not encoded in either preset.

## 3. Verification Performed
- **Check:** `curl` of NCBI efetch for PubMed 8897392 and PMC 2849965, then manual trace of each duration and bout count to the quoted text
- **Result:** PASS. Both abstracts match the brief's preset values; full texts were not readable here.
- **Evidence:** `verification/evidence/FB-02.md`

## 4. Open risks or blockers
- Full texts not read. Warm-up, cool-down, per-session set counts and the final-rest rule are unconfirmed. The Tabata full text is not open access.
- No repo commit made. Working tree changes are left for Atlas to commit on branch `main` at base `d12978f`.
