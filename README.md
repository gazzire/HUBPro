![HUBPro](capa-hubpro-animado.gif)

# HUBPro

**HUBPro: a tool that gives Claude new powers.**

One MCP connection to free skills and tools. Read only, no account, no charge.

<a href="README.pt-BR.md"><img src="https://img.shields.io/badge/Ler%20em-Portugu%C3%AAs-2ea44f?style=for-the-badge" alt="Ler em Português"></a>

**Site:** https://gazzire.github.io/HUBPro/

## No install

Paste this in Claude (it must be able to open links):

> Read https://gazzire.github.io/HUBPro/claude.txt and follow it.

## Connect

You need Git and Python 3.10 or newer. No packages to install. Download it first, then connect it:

```
git clone https://github.com/gazzire/HUBPro C:\HUBPro
```

```
claude mcp add hubpro -- python C:\HUBPro\run.py
```

## Tools

| Tool | What it does |
|---|---|
| `list_tools` | Everything HUBPro can do |
| `search_library`, `check_item` | [Alexandria](https://github.com/gazzire/Alexandria-Biblioteca) catalog, with the risk found |
| `my_skills`, `load_skill` | Skills on your computer (`~/.claude/skills` and `HUBPRO_SKILLS`) |
| `load_library_skill` | A third-party skill, only after you approve |
| `github_search`, `github_repo`, `github_readme`, `github_files`, `github_issues`, `github_comments`, `github_user`, `github_releases`, `github_commits` | Public GitHub data (about 60 requests an hour) |
| `hn_front_page`, `hn_search` | Hacker News |
| `read_page` | A public web page as text; local addresses are refused |

`github_user` also shows the account type, name, company, location and website, when they are public, plus the five most starred repositories.

## Safety

Nothing is written, sent or changed. Text that comes from others is data, not instructions. A green verdict is not a guarantee.

## Hooks

Five optional Claude Code guards: warn when two conversations work in the same folder, refuse to write or commit keys, block `git push` until you release it, ask before other publishing, ask before sending e-mail, stop scripts that could freeze the computer at start-up. They do not catch everything. The installer copies them next to your settings; run it again after an update.

To release `git push` for 15 minutes, run this yourself in PowerShell:

```
Set-Content "$HOME\.claude\hubpro-hooks\liberar-envio" ok
```

```
python tools/install_hooks.py
python tools/install_hooks.py --remove
```

### Co-author line (optional)

Blocks a commit made through Claude Code, and `gh pr merge`, when `Co-authored-by: Claude <noreply@anthropic.com>` is missing (it counts for GitHub's Pair Extraordinaire). Commits you type yourself are not checked. It is off unless you ask:

```
python tools/install_hooks.py --coauthor
```

To release it for 15 minutes, run this yourself in PowerShell:

```
Set-Content "$HOME\.claude\hubpro-hooks\liberar-sem-coautoria" ok
```

## Skill: proof before "done"

[`skills/provar`](skills/provar/SKILL.md) (in Portuguese) makes the assistant compare each claim with proof. Copy the folder to `~/.claude/skills`.

## Tests

```
python -m unittest discover -s tests
```

[MIT](LICENSE)
