# Architecture and source notes

Reviewed during implementation, 2026-11-28:

- Official Claude Code skills: https://code.claude.com/docs/en/skills
  SKILL.md uses YAML frontmatter and Markdown; directory/name becomes the
  command. Project `.claude/skills/` and personal `~/.claude/skills/` are
  standard discovery locations. Description drives automatic selection.
  Supporting scripts and references stay beside SKILL.md.
- Plugin distribution reference: https://code.claude.com/docs/en/plugins
  Plain skill copying needs no marketplace or plugin metadata and preserves
  the requested `/data-path-doctor` command without a plugin namespace.
  Plugin packaging is deferred; no plugin-install compatibility is claimed.
- Python references for maintainers:
  https://docs.python.org/3/library/unittest.html
  https://docs.python.org/3/library/urllib.request.html
  https://docs.python.org/3/library/sqlite3.html
- Optional browser tooling: https://playwright.dev/docs/intro

Only the skills documentation was retrieved during the initial research.
Other links are follow-up official references, not a claim of exhaustive
research or compatibility certification. Framework references are guidance;
no framework dependencies or browsers were installed. Local tests establish
helper behaviour, not Claude Code runtime or framework compatibility.

Implementation choices: progressive disclosure, no paid API, stdlib helpers,
no automatic dependency installs, read-only diagnosis, explicit evidence
statuses. Manifest evidence confirms declaration, not active execution.
