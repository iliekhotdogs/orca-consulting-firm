# Consulting Firm Operating Manual (Orca v2)

This document defines the upgraded **2-tier Partner + Engagement Manager** operating model for your Orca Consulting Firm. It is designed for business and tech engagements (case competitions, hackathons, personal builds, workflow design, and engineering) and specifically solves:

1. **Atlas doing the work itself** → Hard tier rules keep Atlas in a Partner role on real projects.
2. **Handoff & coordination friction** → Dedicated Engagement Manager (`Helm`), strict file-based handoff contracts, and consolidated ops.
3. **QA thrashing & premature completion** → A **Reviewer-gated completion loop** driven by `Gauge` with a built-in circuit-breaker.
4. **Roster gaps** → A complete, zero-gap firm bench (including a Generalist/Misc specialist) that Atlas cherry-picks per project.

---

## 1. Engagement Tiers & Autonomy Rules

Every incoming goal is triaged by **Atlas** into one of three tiers:

| Tier | Typical Scope | Who Coordinates | Who Executes | Approval Gate | QA Loop |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier 0: Simple** | Quick Q&A, single small edit, 1-step synthesis (<10 min) | Atlas | **Atlas solos** | None (auto-runs) | Self-check |
| **Tier 1: Standard** | Single-workstream build, research brief, deck, or script (1–3 bots) | Atlas | Selected specialists + Grunts | **None** (auto-launches & delivers; gates external/destructive actions only) | `Gauge` loops with Atlas (max 3 rounds) |
| **Tier 2: Big Project** | Multi-workstream engagement (case comp, hackathon, full app, workflow overhaul; 3+ bots) | **Helm (EM)** under Atlas | Selected specialists + Grunts | **Pause once** at SOW + Staffing Plan for user approval, then autonomous to delivery | Mid-project sanity check + `Gauge` (and optional `Vex`) loops with Helm (max 4 rounds) |

> **Hard Guardrail on Atlas:** On **Tier 1** and **Tier 2** jobs, Atlas is **forbidden from writing deliverable prose, code, research packs, or slides**. Atlas only scopes, staffs, resolves escalations, and writes the short Partner Executive Cover Note at delivery.

---

## 2. How a Tier 2 Big Project Runs

```mermaid
flowchart TD
    U["User sends Goal"] --> A1["Atlas (Partner): Triage, SOW & Staffing Plan"]
    A1 --> G1{"User Approves SOW & Team?"}
    G1 -- "Revisions" --> A1
    G1 -- "Approved" --> H1["Helm (Engagement Manager): Launches Workstreams in Parallel"]
    H1 --> W["Specialists & Grunts write File-Based Handoffs"]
    W --> MC["Helm: Mid-Project Sanity Check + Milestone Digest"]
    MC --> W2["Specialists finish & assemble Draft Deliverable"]
    W2 --> QA["Gauge (Reviewer): Audits Draft vs. Original BRIEF.md"]
    QA -- "GAPS FOUND (Loop < Max)" --> H2["Gauge prompts Helm with exact gaps & owners"]
    H2 --> W2
    QA -- "Circuit-Breaker Hit" --> ESC["Escalate to Atlas / User"]
    QA -- "APPROVED" --> V{"Vex (Red-Team) Staffed?"}
    V -- "Yes" --> VT["Vex: Strategic/Logic Challenge Pass"]
    VT --> A2["Atlas (Partner): Executive Cover Note & Final Delivery"]
    V -- "No" --> A2
    A2 --> MEM["Helm: Log lessons to firm-memory/correction-log.md"]
```

### Phase 1: Intake, SOW & Staffing (Atlas)
- Atlas reads `firm-memory/correction-log.md` and any matching playbook in `firm-memory/playbooks/`.
- Atlas creates a project folder: `projects/<YYYY-MM-DD>-<slug>/`.
- Atlas writes `BRIEF.md` (goal, definition of done, non-negotiable numbers/facts, constraints, deadline/budget, and **Staffing Plan** selected from `ROSTER_AND_MODELS.md`).
- **Tier 2 Gate:** Atlas presents the concise SOW + Staffing Plan to the user and waits for approval. (Tier 1 skips this pause and launches immediately.)

### Phase 2: Parallel Execution & File-Based Handoffs (Helm)
- Once approved, Atlas hands `BRIEF.md` to **Helm (Engagement Manager)**.
- Helm breaks the brief into `WORKSTREAMS.md` (a DAG of parallel and dependent tasks) and dispatches independent workstreams simultaneously in one Orca Run.
- **No chat-only handoffs:** Every specialist and Grunt writes outputs to `artifacts/` plus a structured `handoffs/HANDOFF-<id>.md` file listing:
  - Exact output paths
  - Key numbers/facts that **must not be altered or dropped**
  - Open assumptions or blockers
- **Mid-Project Sanity Check:** Roughly halfway through (after core research/architecture/data finishes, before final assembly), Helm verifies alignment against `BRIEF.md` and posts a concise **Milestone Digest** to the user *only if* a milestone passed, a decision is needed, or a blocker occurred.

### Phase 3: Reviewer-Gated Completion Loop (Gauge ↔ Helm)
- When Helm believes the deliverable is ready, Helm invokes **Gauge** with `BRIEF.md`, the exact deliverable files, and all `HANDOFF-*.md` manifests.
- **Loop Protocol:**
  1. Gauge checks every acceptance criterion, calculation, citation, and preserved number/fact from `BRIEF.md` and `handoffs/`.
  2. If **any** criterion fails, Gauge writes `qa/REVIEW-round-<N>.md` with `STATUS: CHANGES_REQUIRED`, listing exact defects, file/line locations, and responsible owners, and **prompts Helm directly** to fix them.
  3. Helm dispatches targeted fixes to the owning specialists/Grunts (never fixes specialist work itself unless trivial formatting), updates `STATUS.md`, and re-submits to Gauge.
  4. This loop repeats until Gauge writes `STATUS: APPROVED`.
- **Circuit-Breaker Rules (Anti-Thrash):**
  - Max **3 loops** on Tier 1; max **4 loops** on Tier 2.
  - Or **2 consecutive rounds** with the same unresolved blocker.
  - When tripped, Helm stops the loop and escalates a compact decision packet to Atlas (and the user if a judgment call is required).
- **Optional Red-Team Pass (`Vex`):** On high-stakes strategy/case-comp/hackathon projects, `Vex` runs a focused challenge pass (judge Q&A, weak assumptions, edge cases) once `Gauge` approves spec compliance.

### Phase 4: Partner Delivery & Institutional Memory (Atlas + Helm)
- Atlas reviews Gauge's `APPROVED` report and the final deliverable, writes a crisp **Partner Executive Summary** (what was delivered, evidence of QA pass, key trade-offs, and any decisions needed), and presents it to the user.
- **External/Destructive Gate:** Deploying, pushing to external repos, sending emails, or modifying external systems always requires explicit user sign-off.
- Helm appends any process failures or reusable wins to `firm-memory/correction-log.md`.

---

## 3. Standard Project Workspace Layout

Every Tier 1 and Tier 2 job lives in its own self-contained folder so no context is lost between agents:

```text
projects/<YYYY-MM-DD>-<project-slug>/
├── BRIEF.md                 # Written by Atlas: goal, DoD, constraints, staffing, must-keep facts
├── WORKSTREAMS.md           # Written by Helm: task DAG, owners, dependencies, output paths
├── STATUS.md                # Maintained by Helm: live compact digest (owner, state, next action)
├── handoffs/
│   ├── HANDOFF-01-scout.md  # Structured handoff contracts between bots
│   └── HANDOFF-02-ledger.md
├── artifacts/               # Working files, code, data, slides, drafts
├── qa/
│   ├── REVIEW-round-1.md    # Gauge QA reports (CHANGES_REQUIRED / APPROVED)
│   └── REDTEAM-vex.md       # Optional Vex challenge report
└── FINAL_DELIVERABLE/       # Clean client-ready outputs handed to the user
```

---

## 4. What Changed From Your Previous Setup

| Area | Previous Setup | New Setup (v2) |
| :--- | :--- | :--- |
| **Coordinator Bottleneck** | Atlas scoped, coordinated, routed QA, and often ended up doing IC work itself | **2-Tier Partner (`Atlas`) + Engagement Manager (`Helm`)**; Atlas solos *only* Tier 0 simple tasks |
| **Ops Overhead** | 3 separate admin bots (`Client Intake`, `Proposal & Scope`, `Delivery & Status`) | Consolidated into **Atlas** (Intake/SOW) + **Helm** (Delivery/Status) with templates — fewer handoff hops |
| **Roster Coverage** | Missing dedicated Strategy/Architect, deep Researcher, Visual/Deck Designer, EM, Red-Team, and Misc | Full **14-bot bench** covering all business + tech gaps + `Relay` (Misc/Generalist) |
| **Approval Friction** | Staffing plan approval required on every job | **Tiered autonomy**: Tier 0 & Tier 1 auto-run; Tier 2 pauses once at SOW/Staffing |
| **QA & Completion** | Gauge reviewed once at the end and routed through Atlas | **Reviewer-gated loop**: Gauge prompts Helm directly until `APPROVED` (with circuit-breaker) |
