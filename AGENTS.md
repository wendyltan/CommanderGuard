# CommanderGuard

Read `/Volumes/ExtSSD/AGENTS.md` (offline: `~/.config/agent-workstyle/AGENTS.md`). Public README privacy/link checks, shell syntax, and CLI verification entrypoints are enforced by `tests/test_policy_guards.py`.

## Irreducible Boundaries
- **Bilingual README Sync:** Update both `README.md` and `README.en.md` in the same delivery whenever user-visible features, labels, defaults, permissions, or recovery boundaries change. Keep public docs free of personal logs or unsupported install claims.
- **Recovery & Authorization:** Keep strict task, process, cloud-call, and cooldown guards on auto-recovery. One-time manual authorization applies only to the shown service instance—never persist replayable auth, alter permanent toggles, run arbitrary commands, or log external restarts as Guard auto-recovery.
- **Safe Verification:** Preview and `--self-test` must never mutate live state or touch live Commander; real disconnect/restart tests require explicit authorization. Run `./build.sh`, `--self-test`, `--preview-ui --verify-ui` (light & dark), and `python3 -m unittest discover -s tests -q`.
