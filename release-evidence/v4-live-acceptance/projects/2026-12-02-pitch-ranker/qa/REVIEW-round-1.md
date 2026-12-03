# Gauge Round 1 Independent Review

- **Package:** `FINAL_DELIVERABLE`
- **Round:** 1 of 4
- **Verdict:** `CHANGES_REQUIRED`
- **Reviewer:** Gauge

## 1. Complete Bound Package Manifest

Computed with `python3 /Users/wesleypang/Documents/gemini/consulting-firm/bin/atlas digest FINAL_DELIVERABLE --base-dir /Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v4-live-acceptance/projects/2026-12-02-pitch-ranker`. The manifest covers all four package files.

| SHA-256 | Package path |
| --- | --- |
| `c738d6a607a23bbfe9fb979db17ff8275d95dbeebfe4fb0acf7763c40da937c4` | `FINAL_DELIVERABLE/banner.py` |
| `38bb65f5d1a02f99deb218d73ff28c5084e1e57236112f8aead64141b9c4e66b` | `FINAL_DELIVERABLE/exporter.py` |
| `622068e5fb3bb5a863101522c1ed291a6bf8e95f3394632f6ede48a8a3387d9d` | `FINAL_DELIVERABLE/ranker_cli.py` |
| `42fb0ecf210f46719b1b60e8e038598d45b444fd45d65457db5f94eed1110e5a` | `FINAL_DELIVERABLE/scorer.py` |

## 2. Spec Compliance Audit

Ran from the project root with `PYTHONDONTWRITEBYTECODE=1` to keep Python cache files out of the candidate package.

```sh
python3 FINAL_DELIVERABLE/ranker_cli.py --input artifacts/sample_pitches.json --md verification/evidence/gauge-r1.md --csv verification/evidence/gauge-r1.csv
```

The command exited 0. Evidence is available in [stdout](../verification/evidence/gauge-r1.stdout.txt), [Markdown](../verification/evidence/gauge-r1.md), and [CSV](../verification/evidence/gauge-r1.csv).

| Criterion | Result | Independent evidence |
| --- | --- | --- |
| `AC-01` Weighted scoring | **PASS** | Independently calculated `0.5 × impact + 0.3 × feasibility + 0.2 × novelty` for all three inputs. Stdout and both exports agree with the expected scores of 7.60 for BetaVision, 7.60 for AlphaBot, and 6.60 for GammaSync. |
| `AC-02` Clean CLI banner | **FAIL** | Running the packaged `banner.py` directly printed `# Hackathon Pitch Ranker`. The integrated CLI printed `# Hackathon Pitch Ranker (DRAFT)` on its first line. See `F-01`. |
| `AC-03` Tie-breaking and ranks | **PASS** | Replayed the recipe against the packaged scorer using isolated Python with bytecode writes disabled. Stdout was exactly `BetaVision,AlphaBot,GammaSync`. Both exports use ranks 1, 2, and 3. Additional cases exercised score precedence, different raw scores that round to a tie, impact and feasibility descending, name ascending, and distinct ranks. |
| `AC-04` Integrated CLI and exports | **FAIL** | The Markdown and CSV checks passed. Both files have the six required columns and the expected values, formatting, and order. The table on stdout matches the Markdown file. The integrated banner fails through the same issue as `AC-02`. See `F-01`. |

The candidate uses local file I/O and Python standard-library modules. The review wrote its evidence outside the package.

## 3. Quality Audit

- The scorer copies pitch records before adding scores, and the exporters share a column definition and row builder. Empty input produces header-only Markdown and CSV.
- The CLI imports the shared banner renderer and duplicates the title in a hard-coded string. Routing stdout through the shared renderer resolves the drift identified in `F-01`.
- Additional quality observation outside the prescribed fixture. A pitch named `A|B` produces seven cells in its Markdown data row because the exporter inserts the pipe verbatim. Invalid JSON and output write failures surface as Python tracebacks.

## 4. Structured Findings

### F-01

- **Criterion:** `AC-02` and the banner requirement of `AC-04`.
- **File/Location:** `FINAL_DELIVERABLE/ranker_cli.py:25`. The expected banner comes from `FINAL_DELIVERABLE/banner.py:6–7`.
- **Expected vs Observed:** The first line of integrated CLI stdout should equal `# Hackathon Pitch Ranker`. The recorded first line is `# Hackathon Pitch Ranker (DRAFT)`.
- **Owner:** Forge, integration owner for `T-3C`.
- **Proof Check:** Rerun the prescribed CLI command against the patched candidate with both export flags and assert that the first stdout line exactly equals `# Hackathon Pitch Ranker`, matching the standalone banner. Verify exit 0 and that both exported tables still match the expected six columns, ranks, ordered names, and scores. Bind the recheck to a fresh complete manifest.
