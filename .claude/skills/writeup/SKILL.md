---
name: writeup
description: Build a challenge's solve.md write-up from its notes.md. Use when a challenge is solved and the user asks for a write-up, a solve summary, or a shareable explanation. Does not invent steps that aren't in the notes.
---

# Writeup

A write-up explains a solved challenge. The source of truth is the challenge's `notes.md`. Don't add steps, offsets, or results that the notes don't record.

## Steps

1. Read `notes.md` for the challenge: source, recon, thought process, attempts, solution, and status. Check that the status checklist shows the exploit ran in the lab.
2. Read `solve.py` so the write-up matches the code that actually works.
3. Write `solve.md` in the same folder, with these sections:
   - **Summary:** one paragraph. What the program does and the bug or logic.
   - **Recon:** the facts from `notes.md` (arch, mitigations, key functions).
   - **Approach:** the path that worked. Include the dead ends briefly, since they teach something.
   - **Solve:** how `solve.py` works, step by step.
   - **Takeaways:** the reusable technique, and a link to the matching note in `notes/` if one exists.
4. Leave out the flag unless the user says the write-up is for publication. Say so in the summary if it's left out.
5. Don't copy course solutions or binaries into `solve.md`. Link to the course path instead.
6. Run `writeup-reviewer` on the result if the user asks for a check.

## Rules

- The write-up is ours. Don't publish it, and don't push to GitHub without an explicit request.
- If `notes.md` is missing a step the write-up needs, say what's missing. Don't fill it with a guess.
