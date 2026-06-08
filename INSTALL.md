# Installing the acme-process skills

Replace `acme-corp/acme-docs` with the real repo path.

---

## Claude Code

```bash
# once
/plugin marketplace add acme-corp/acme-docs
/plugin install acme-process@acme-docs
```

**After install, does the user do anything to stay up to date?**
No, if auto-update is on. Claude Code refreshes the marketplace and updates
installed plugins at startup; it just prompts `/reload-plugins` when something
changed. To make this hands-off across a team, an admin enables it centrally
(see `examples/consumer-config/claude-settings.json`). Without auto-update, the
user would have to run `/plugin marketplace update acme-docs` manually.

To pin a version instead of tracking latest:

```bash
/plugin marketplace add acme-corp/acme-docs@v1.0.0
```

---

## GitHub Copilot — CLI / VS Code via `gh skill`

```bash
# once (gh CLI >= 2.90); --scope user = all of this user's projects
gh skill install acme-corp/acme-docs acme-api-conventions --scope user
gh skill install acme-corp/acme-docs acme-service-scaffold --scope user
```

**After install, does the user do anything?**
Yes — there is no background pull. The user (or a scheduled job) runs:

```bash
gh skill update
```

Pin for reproducibility with `--pin <tag-or-sha>`; pinned skills are skipped by
`update` until you reinstall with a new pin.

---

## GitHub Copilot — VS Code as an agent plugin

Two ways:

**A) Add the marketplace** (recommended, gets the whole plugin):
add to `settings.json`

```json
"chat.plugins.marketplaces": ["acme-corp/acme-docs"]
```

then Extensions view → search `@agentPlugins` → Install **acme-process**.

**B) Per-project recommendation** for a whole team: commit
`examples/consumer-config/vscode-workspace-settings.json` content into the
consuming repo's `.claude/settings.json` (or `.github/copilot/settings.json`).
Team members get prompted to install automatically.

**After install, does the user do anything?**
VS Code checks for plugin updates every 24h when `extensions.autoUpdate` is on,
pulling changes from the cloned marketplace repo. Otherwise: Command Palette →
**Extensions: Check for Extension Updates**.

---

## Other agents (Cursor, Codex, Gemini, …)

`gh skill` writes to the right directory for each host:

```bash
gh skill install acme-corp/acme-docs acme-api-conventions --agent cursor --scope user
```

Or clone into the agent's skills directory and `git pull` to update.

---

## The honest summary on "install once, never touch again"

| Tool                        | First install | Stays current automatically?                          |
| --------------------------- | ------------- | ----------------------------------------------------- |
| Claude Code (marketplace)   | 2 commands    | **Yes**, if auto-update enabled (centrally enforceable) |
| Copilot CLI (`gh skill`)    | 1 cmd/skill   | No — run `gh skill update` (or schedule it)           |
| Copilot VS Code (plugin)    | add + install | Yes-ish — every 24h if `extensions.autoUpdate` on     |
| Cursor / others             | 1 cmd/skill   | No — `gh skill update` or `git pull`                  |

For guaranteed zero-effort freshness across *all* tools, keep the stable process
in these skills and put volatile content (e.g. live code samples) behind a docs
MCP server the skills point to — that updates entirely server-side.
