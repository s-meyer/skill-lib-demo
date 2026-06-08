# acme-docs

Acme's internal engineering docs, packaged **once** as agent skills and served to
**Claude Code, GitHub Copilot (CLI + VS Code), and other SKILL.md-compatible
agents** from this single repository.

## Why one repo works for all tools

The agent-plugin format is shared across Claude Code, GitHub Copilot CLI, and
VS Code. They all read the same `SKILL.md` files, and VS Code/Copilot recognise
the Claude-format manifests directly. So:

- **The documentation content lives exactly once**, under
  `plugins/acme-process/skills/`.
- The only per-tool files are two tiny manifests that contain **no doc content**:
  `.claude-plugin/marketplace.json` and `plugins/acme-process/.claude-plugin/plugin.json`.

## Layout

```
acme-docs/
├── .claude-plugin/
│   └── marketplace.json          # marketplace entry point (lists the plugin)
├── plugins/
│   └── acme-process/
│       ├── .claude-plugin/
│       │   └── plugin.json        # plugin manifest (Claude format; also read by VS Code + Copilot CLI)
│       └── skills/                # ← SINGLE SOURCE OF TRUTH (the actual docs)
│           ├── acme-api-conventions/
│           │   ├── SKILL.md
│           │   ├── references/error-codes.md
│           │   └── examples/python_client.py
│           └── acme-service-scaffold/
│               ├── SKILL.md
│               ├── references/repo-layout.md
│               └── scripts/scaffold.sh
├── examples/consumer-config/      # copy-paste configs for teams that consume these skills
├── .github/workflows/validate.yaml
├── INSTALL.md                     # what END USERS run, per tool
└── README.md
```

## Design notes / gotchas baked in

- **`skills/` is auto-discovered**, so the `skills` field is intentionally
  **omitted** from `plugin.json` (Claude Code rejects the manifest if it is
  present; both tools default to `skills/` anyway).
- **Names are plain kebab-case** with no namespace prefix, in both the
  `SKILL.md` frontmatter and the manifests. A prefix like `acme/foo` causes a
  *silent* load failure.
- Each skill directory name **matches** the `name:` in its `SKILL.md`
  frontmatter (required, else the skill is silently skipped).
- Skills use **progressive disclosure**: the `SKILL.md` is short and points to
  `references/` and `examples/` that load only when needed.

## Updating the docs (publisher workflow)

1. Edit the `SKILL.md` / reference files under `plugins/acme-process/skills/`.
2. **Bump the version** in BOTH `marketplace.json` (the plugin entry) and
   `plugins/acme-process/.claude-plugin/plugin.json`. Updates key off the version.
3. Tag a release (recommended) so consumers can pin: `git tag v1.1.0 && git push --tags`.
4. Push. Consumers pick it up per their tool's update mechanism (see INSTALL.md).

See `INSTALL.md` for exactly what each end user does — including whether they
need to do anything after the first install.
