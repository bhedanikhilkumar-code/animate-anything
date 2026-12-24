## Summary

Describe what this PR changes and why.

## Checklist

- [ ] No vendor-only variables (e.g., `${CLAUDE_SKILL_DIR}`) added to `skills/*/SKILL.md`
- [ ] `python3 -m py_compile install.py skills/*/scripts/*.py` passes
- [ ] All `skills/*/examples/*.json` files parse cleanly
- [ ] Installer smoke test passes (`python3 install.py --list` / `--target all --dry-run`)
- [ ] Updated docs if flags, platforms, or skill behavior changed
- [ ] Included screenshots/GIFs if a visual template changed

## Tested on

- OS:
- Python version:
- AI Agent(s):
