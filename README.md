<p align="center"><img src="docs/icon.png" width="82" alt=""></p>
<h1 align="center">Trial Notes</h1>
<p align="center">Private interviews for open source maintainers.</p>
<p align="center"><a href="https://github.com/oleg-koval/trial-notes/actions/workflows/checks.yml"><img src="https://github.com/oleg-koval/trial-notes/actions/workflows/checks.yml/badge.svg" alt="Checks"></a> <img src="https://img.shields.io/badge/Python-3.9%2B-123f37" alt="Python 3.9+"> <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache_2.0-123f37" alt="Apache 2.0"></a></p>

---

A download tells you someone fetched a file. It doesn't tell you what they tried next. Trial Notes keeps a private record of that conversation, including the people who installed your tool and went back to doing the job by hand.

Use it for one project or several. It needs Python 3.9+ on Linux or macOS. No account, server, Git integration or AI agent required.

## Try it without saving real data

From the repository root, run this example in a temporary home. The example is fictional.

```sh
(
  tmp=$(mktemp -d) || exit 1
  export HOME="$tmp"
  printf '%s\n' '{"alias":"t01","stage":"quit","walkthrough":["Installed the CLI","Looked for the import command"],"next_action":"Used a spreadsheet"}' | hooks/after-interview example
  ./trial-notes summary example
  printf '%s\n' '{"alias":"t01"}' | ./trial-notes forget example
)
```

The first report shows one walkthrough, one person who stopped and zero confirmed trials. The final report has no participants. Run `python3 -B -m unittest discover` to test the CLI and hook.

## Plug it into a project

- **CLI:** Run `./trial-notes summary PROJECT` or put the executable on your PATH. Use a distinct lowercase project slug, for example `editor` or `compiler`. Identifiers start with a letter or digit and use at most 63 lowercase ASCII letters, digits, underscores or hyphens.
- **Hook:** After reviewing a volunteer's account, pass one sanitized JSON object to `hooks/after-interview PROJECT` on stdin. It runs `put` and returns counts as JSON. Exit 2 means the input or storage needs attention. This is an explicit event hook, not a background listener. Never connect it to raw chat, Git commits or analytics.
- **Agent skill:** Point your agent's skill directory at this reviewed checkout under the name `trial-notes`, or copy the checkout there. Read [SKILL.md](SKILL.md) for the interview prompts. No provider-specific APIs.

## What counts?

Use one stable `alias` per participant within a project. Always send the full record. `put` replaces an earlier record for that alias. `forget` takes only `alias` on stdin. Stages describe the latest outcome:

| Stage | What happened |
| --- | --- |
| `volunteered` | Offered to help. |
| `setup` | Couldn't install or configure it. |
| `quit` | Installed but stopped before using it on a real task. |
| `trying` | Started a task, no reported result yet. |
| `confirmed` | An independent person reported a task in their own repo and its result, even if it failed. |
| `repeat` | They returned without prompting for another task. Also counts once under confirmed. |

For confirmed or repeat, include `independent: true`, `own_repo: true`, `task` and `result`. Repeat also requires `second_task`. These are self-reported, not independently verified. For a walkthrough include 2–30 ordered steps in `walkthrough`. Mark `installed_then_quit: true` to retain that history after a participant returns. Optional notes: `friction`, `docs`, `next_action`, `feedback_issue` and `release`. Each note or step is a nonempty string up to 500 characters. Verify release status separately.

## Privacy and limits

Only record information a volunteer agreed to share. Use aliases, not handles. Notes are plaintext under `~/.local/state/trial-notes/PROJECT.json` with owner-only permissions and per-project locking. Free text isn't automatically redacted. Keep the directory out of version control and shared backups. `forget` removes a record from the current file, not from backups. Protect any input files too. No network calls. Treat counts for small groups as private.

Apache-2.0. See [LICENSE](LICENSE).

[Support](SUPPORT.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changes](CHANGELOG.md) · [Maintainer](https://github.com/oleg-koval)
