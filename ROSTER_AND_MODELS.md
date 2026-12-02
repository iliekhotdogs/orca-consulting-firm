# Firm Roster & Model Assignment Matrix

Atlas selects **only the bots needed** for each project from this 14-bot bench.

## Model Subscription Tiers Used
Assignments are balanced across **Claude Pro**, **ChatGPT Plus/Pro (OpenAI)**, and **Gemini Pro** so you get the best capability per role without burning flagship quotas on mechanical grunt work:

- **Flagship Reasoning / Synthesis:** `Claude Opus 4.6` / `GPT-5.4 (Thinking)` / `Gemini 2.5 Pro`
- **Balanced Execution & Coordination:** `Claude Sonnet 4.6` / `GPT-5.4` / `Gemini 2.5 Pro`
- **Fast / High-Volume Grunt Work:** `Gemini 2.5 Flash` / `Claude Haiku 4.5` / `GPT-5.4 Mini`

*(If your Orca config uses different model aliases, map each bot to the equivalent tier listed in the **Fallback** column.)*

---

## Full Firm Bench (14 Bots)

| # | Bot | Role / Practice | When Atlas Staffs Them | Primary Model | Fallback Model | Why This Model |
| :- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Atlas** | Managing Partner | **Always** (Entry point; solos Tier 0 only) | **Claude Opus 4.6** | GPT-5.4 (Thinking) | Strongest executive judgment, scoping precision, and concise partner communication |
| 2 | **Helm** | Engagement Manager (EM) | **All Tier 2 projects** (1 per active big project) | **Claude Sonnet 4.6** | GPT-5.4 | Reliable multi-step orchestration, strict instruction following, fast enough for frequent status/handoff turns |
| 3 | **Compass** | Strategy & Architecture Lead | Case comps, workflow design, product/system architecture | **GPT-5.4 (Thinking)** | Claude Opus 4.6 | Deep structured reasoning for trade-off matrices, MECE frameworks, and system design |
| 4 | **Scout** | Research & Market Intelligence | Market sizing, competitor research, tech/literature sweeps | **Gemini 2.5 Pro** | GPT-5.4 | Massive context window for digesting many sources/PDFs and synthesizing cited evidence packs |
| 5 | **Forge** | Principal Engineer | Coding, hackathons, prototypes, automations, debugging | **Claude Sonnet 4.6** *(or Opus 4.6 for hard bugs)* | GPT-5.4 (Codex) | Best-in-class coding, refactoring, and tool-use reliability |
| 6 | **Ledger** | Financial & Quantitative Analyst | Financial models, unit economics, CSV/data analysis, metrics | **GPT-5.4 (Thinking)** | Gemini 2.5 Pro | High mathematical rigor, formula accuracy, and structured quantitative verification |
| 7 | **Quill** | Editorial & Communications Lead | Reports, memos, proposals, pitch scripts, docs | **Claude Opus 4.6** | Claude Sonnet 4.6 | Cleanest executive prose, narrative flow, and zero-fluff consulting tone |
| 8 | **Prism** | Presentation & Visual Designer | Slide decks, HTML/CSS prototypes, Mermaid diagrams, UI polish | **Gemini 2.5 Pro** | Claude Sonnet 4.6 | Strong multimodal/visual layout intuition for decks, diagrams, and frontend polish |
| 9 | **Relay** | Generalist / Misc Specialist | Oddball/cross-cutting tasks that don't fit a single practice | **GPT-5.4** | Claude Sonnet 4.6 | Versatile jack-of-all-trades that adapts quickly to unconventional project needs |
| 10 | **Gauge** | Independent QA & Spec Reviewer | **All Tier 1 & Tier 2 jobs** (Drives completion loop) | **GPT-5.4 (Thinking)** | Claude Opus 4.6 | Cross-vendor independence (reviews Claude/Gemini drafts with OpenAI reasoning) to avoid shared blind spots |
| 11 | **Vex** | Red-Team / Devil's Advocate | High-stakes case comps, hackathons, major strategy/architecture | **Claude Opus 4.6** | GPT-5.4 (Thinking) | Sharp adversarial critique, judge Q&A prep, and assumption stress-testing |
| 12 | **Grunt 1** | Doc Cleanup & Extraction | PDF/doc parsing, formatting, structured table extraction | **Gemini 2.5 Flash** | Claude Haiku 4.5 | Huge context + ultra-fast/cheap for bulk document ingestion |
| 13 | **Grunt 2** | Mechanical Scripts & Checks | Small scripts, test/lint runs, schema & number checks | **Claude Haiku 4.5** | GPT-5.4 Mini | Fast, accurate, low-cost execution for bounded technical chores |
| 14 | **Grunt 3** | Source Triage & Link Checks | Quick public-source sweeps, URL validation, fact lookups | **Gemini 2.5 Flash** | GPT-5.4 Mini | Fast parallel web/source triage without burning flagship quota |

---

## Cross-Vendor Review Rule (Built-In Quality Multiplier)
Notice that **Gauge** defaults to **OpenAI (`GPT-5.4 Thinking`)** while **Forge / Quill / Helm** default to **Claude** and **Scout / Prism** default to **Gemini**. Pairing different model families between *author* and *reviewer* measurably reduces correlated blind spots during the Reviewer-gated QA loop.

## Typical Staffing Presets (Quick Reference for Atlas)
- **Case Competition:** `Helm` + `Compass` + `Scout` + `Ledger` + `Quill` + `Prism` + `Gauge` + `Vex` (+ `Grunt 1/3` as needed)
- **Hackathon Sprint:** `Helm` + `Compass` + `Forge` + `Prism` + `Quill` (pitch) + `Gauge` (+ `Grunt 2`)
- **Workflow / Systems Design:** `Helm` + `Compass` + `Forge` + `Quill` + `Gauge` (+ `Relay` for tool glue)
- **Coding / Personal Build:** `Forge` + `Gauge` (Tier 1) — add `Helm` + `Compass` + `Prism` + `Grunt 2` if Tier 2
- **Quick Research / Analysis Brief (Tier 1):** `Scout` + `Ledger` (or `Quill`) + `Gauge`
