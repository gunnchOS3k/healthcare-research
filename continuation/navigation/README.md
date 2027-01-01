# Synthetic navigation audit

[Practice prototype](practice.html) • [Design](protocol.md) • [Frozen inputs](freeze.txt)

Run `python3 -B run.py --output replay` and `python3 -B -m unittest discover -v` here. Standard library Python 3.9+, no randomization. Optional `node browser.cjs` uses Playwright with local Chrome and offline contexts at 320 and 1200 pixels. [Browser checks](browser.log) cover keyboard, error handling, restore, reset and language switching. Keyboard type-ahead selects Thursday. An initial ArrowDown-only attempt left the selection empty on this host. Test native controls on target platforms separately.

- [PH-05](PH-05/learn.md). A barrier flag is a synthetic failure. Repair codes list steps, not hours. A first block of zero means success. Unreached counts exclude the first failed step. [Priority comparison](results/priorities.csv) uses a shared remediation budget.
- [PE-03](PE-03/learn.md). The guide shows all proposed labels. Flags describe separate fictional gaps. English fallback assumes switching is possible. AI-assisted Spanish and Arabic wording needs qualified review. No actual consent flow.
- [PE-05](PE-05/learn.md). The demo represents the clear path and permits recovery after a stop. The scoring model counts only the first attempt. Synthetic design choices do not expose real users to deliberate traps.

The models offer scripted evidence for D03 and D04. They cannot determine portal participation in D01, validate assistive gestures in C04 or prove correction reliability for G19. No assistive software, users, production services or actual bookings were evaluated.
