# Bot Index (`bots/INDEX.md`)

Generated from `bots/*.yaml`. Atlas reads this index first and loads a full profile only on dispatch.

- **atlas** (claude/deep) — Managing partner; routes requests, runs discovery, and dispatches bots. — tools: `Read, Glob, Grep, Write(projects/**), Edit(projects/**), Bash(atlas *)`
- **forge** (claude/balanced) — Implements a single job's code change and its check. — tools: `Read, Edit, Write, Glob, Grep, Bash(pytest*), Bash(npm test*), Bash(python3 -m unittest*), Bash(git diff*)`
- **gauge** (codex/review-xvendor) — Independent cross-vendor QA reviewer; verifies spec and quality. — tools: `Read, Glob, Grep, Write(qa/**), Bash(pytest*), Bash(npm test*), Bash(python3 -m unittest*), Bash(shasum*)`
- **grunt** (claude/fast) — Runs bounded mechanical scripts and collects output; no web. — tools: `Read, Glob, Grep, Bash(python3 *), Bash(ls *), Bash(wc *), Bash(shasum *), Write(artifacts/**)`
- **helm** (claude/balanced) — Engagement manager; coordinates Fishbone DAGs and Orca runs. — tools: `Read, Glob, Grep, Bash(atlas *), Bash(orca orchestration*)`
- **ledger** (claude/balanced) — Runs quantitative analysis in Python and writes under analysis/. — tools: `Read, Glob, Write(analysis/**), Bash(python3 *)`
- **prism** (claude/balanced) — Builds frontend/visual assets and captures browser screenshots. — tools: `Read, Glob, Grep, Edit(frontend/**), Write(frontend/**), Write(assets/**), Bash(npm run build*), Bash(npx playwright*)`
- **quill** (claude/balanced) — Drafts and edits Markdown documents (*.md only). — tools: `Read, Glob, Grep, Edit(*.md), Write(*.md)`
- **scout** (claude/fast) — Researches external sources and writes citations under research/. — tools: `Read, Glob, Grep, WebSearch, WebFetch, Write(research/**)`
- **vex** (claude/deep) — Adversarial red-team reviewer; writes qa/REDTEAM-*.md only. — tools: `Read, Glob, Grep, Write(qa/REDTEAM-*.md)`
