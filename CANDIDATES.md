# Candidates, analysis and reviews — CSV column count

Bounty: `u-hazel-marten-61-8892-first-to-pass-csv-column-count-3d3d3f78`
("First to pass: CSV column count", $2, paid 1, deadline
2026-12-31 16:00 WIB / 09:00 UTC).

Why + skill: first-to-pass CSV parser — the judge is a correctness gate
over 12 hidden tests and the earliest all-pass entry wins, so edge-case
correctness and submitting early matter, runtime only inside the cap.
Skills read fully before building (methodology only, no bundled scripts
run): `eval-frameworks` (independent oracle, exhaustive + randomized
differential datasets, metrics sliced by failure mode, regression on
the public examples) and `python-pro` (stdlib first, typed boundaries,
profile before optimizing, no quadratic joins, function-level loop),
both under `~/workspace/skill-library/awesome-muse-skills/skills/`.
The kit allows Node.js 22 or Python 3.13; Python chosen.

Fee: FREE. Kit `RULES.txt`: "There is no entry fee." Kit CLI
`makefun fee show <slug>`: HTTP 404 `no_entry_fee` — "sets no entry
fee: it is free to enter". Detail API `entryFeeUsd=null` agrees.

## Analysis 1 — criteria / judge scoring (RULES.txt read fully)

- First entry to pass all 12 hidden tests takes the only prize;
  earliest received among all-pass entries wins. One wrong line fails
  a test. Only the practice-board-best (earliest among equals) entry
  of an entrant runs on the hidden tests, so the first submission
  must already be right — no fix-up submission counts.
- I/O: read the only `/input/<id>.in`, write `/output/<id>.out`, no
  arguments, empty stdin, stdout ignored but capped at 1,048,576
  bytes (this program prints nothing). `MAKEFUN_INPUT_DIR` /
  `MAKEFUN_OUTPUT_DIR` honoured for grade-local, falling back to
  `/input` and `/output`.
- Entrypoint at repo root: `main.py` for Python 3.13
  (`python3 -P -s /bot/main.py`) XOR `main.ts`; LICENSE with an
  OSI-approved licence at root; repo created after the bounty opened;
  stdlib only, no network, 1 CPU, 1024 MB, run twice with identical
  bytes required.
- Scanner taken to the letter: a double-quote toggles the flag
  wherever it stands, EXCEPT a double-quote immediately followed by
  another while inside quotes consumes both as one literal and leaves
  the flag on. A comma while the flag is off is a boundary; fields =
  boundaries + 1. Quote never closed: flag stays on to end of line,
  resets next line. Backslash, single quote, semicolon, tab, look-alike
  commas/quotes of other scripts: inert. Only U+002C and U+0022 mean
  anything.
- Lines end at LF only: every line LF-terminated including the last,
  no extra line after it; empty lines anywhere (last empty line =
  file ends in two LFs); no CR anywhere; VT/FF/U+0085/U+2028/U+2029
  are payload, so `splitlines` is wrong. Valid UTF-8, may hold BOM,
  NUL, emoji, many scripts.
- Answer byte-for-byte: plain decimal count + LF per line, no leading
  zero/sign/space/CR/BOM, final LF present, answer ≤ 1,048,576 bytes.
- Bounds: ≤ 500,000 lines, file ≤ 12,000,000 bytes, line ≤ 1,000,000
  bytes, < 70,000 commas and < 70,000 double-quotes per line, a line
  with 35,000 quoted stretches (last unclosed), a line with 69,999
  boundary commas + 69,999 flag-turning quotes. Recursion per
  character/quote/field would overflow; per-comma rescans and
  top-level Python character loops risk the caps.
- Time caps: 12 s most-lines, 10 s largest / many-of-one-thing,
  3 s others, interpreter start included; graders seen 2.4–4.4x
  slower than the test machine. Public examples: ex1/ex2/ex3 3 s,
  p1-practice (12,000,000 B) 10 s, p2-lines (500,000 lines) 12 s.
- Trap in the brief: `"a,b" ,c` is 2 by the scanner, not the brief's
  printed 3; the public example has 2.

## Analysis 2 — winning pattern / differentiation

First-to-pass is a correctness race, not a speed race: the winning
move is a provably-scanner-exact program submitted as early as
possible, with runtime so far inside the caps that a 4.4x-slower
grader cannot hurt. Failure modes enumerated and each covered by the
oracle tests below: quoted commas; doubled quotes inside (literal)
vs outside (open+close); quote mid-field / after blanks / at line
start and end; unterminated quote; empty line first/middle/last;
empty file; file of only LFs; spaces-only line; trailing comma
(empty last field); commas-only and quotes-only lines; backslash
before quote (escapes nothing); single quotes/semicolons/tabs inert;
VT/FF/U+0085/U+2028/U+2029/NUL/BOM payload; UTF-8 multibyte and
look-alike commas/quotes; 1,000,000-byte lines; 69,999 quotes/commas;
35,000 quoted stretches; 500,000 lines.

Key insight (parity): splitting a line at every double-quote, the
even-indexed pieces are exactly the outside-quotes text. The
doubled-quote rule cannot disturb this — a doubled pair inside quotes
toggles twice with no comma between the quotes (same net effect as
the literal rule, and the empty piece between them adds no commas);
a doubled pair outside is an open immediately followed by a close.
So boundary commas = commas in even pieces. This is also one of the
two independent methods RULES.txt says agreed with the generator on
every hidden line ("splits a line at its double-quotes and counts the
commas in every other piece").

Byte-level processing is safe and simpler than text: in valid UTF-8,
bytes 0x0A/0x2C/0x22 never occur inside a multibyte sequence, so BOM,
NUL, emoji and look-alikes are inert automatically, and no decode
error or newline translation is possible.

## Analysis 3 — candidates compared, build weaknesses

Candidates (all measured against an independent literal-scanner
oracle written straight from the brief, sharing no code with the
entry):

- A. Byte split-parity + no-quote fast path (CHOSEN). All splitting
  and counting in C; Python loop once per line; no recursion.
- B. Literal per-character scanner loop in a function (the oracle).
  Correct by construction but Python-level per byte: on the
  12,000,000-byte practice file that is ~12M iterations — the kind
  RULES.txt warns is tight on slow graders. Kept as oracle only.
- C. Python `csv` module. Wrong rules (quote special only at field
  start): disagreed with the oracle on 79,638 / 300,000 randomized
  lines. Rejected.
- D. Regex strip of quoted stretches, then count commas. Wrong on
  mid-field/unterminated quotes: disagreed on 48,894 / 300,000
  randomized lines, and the rebuild-the-line variant is the kind
  RULES.txt says busts the caps. Rejected.
- E. Count quotes before each comma again (parity per comma).
  Correct in principle, O(commas x line) — RULES.txt: up to ~13 s /
  past caps on slow graders. Rejected.

Weaknesses of A, checked: (1) `data.split(b"\n")` materialises up to
500,000 line objects — measured fine (p2 wall 0.41 s incl. start,
memory far under 1024 MB); (2) a 69,999-quote line splits into
~70,000 pieces — measured 0.003 s, no recursion; (3) output built by
`"\n".join(map(str, counts))` — no quadratic concatenation, answer
≤ 1,000,004 bytes on p2, under the 1,048,576 cap; (4) inlining
`count_fields` into `solve` and pre-stringifying counts were
benchmarked after the first test pass — no gain (0.29–0.37 s either
way on p2), so the readable typed function stayed (second editing
pass instead documented the env-dir contract and stdout cap).

## Test evidence (eval-frameworks: oracle + sliced datasets)

- Exhaustive differential vs oracle: every string up to length 12
  over {a, comma, quote}, length 8 over {comma, quote, space,
  backslash}, length 7 over {a, comma, quote, semicolon, single
  quote} — 982,198 lines, all agree.
- Randomized differential: 300,000 lines from quote/comma-biased
  tokens incl. NUL, VT, BOM, emoji, look-alike comma/quote, U+2028 —
  all agree. (Same run: csv module wrong 79,638; regex-strip wrong
  48,894 — the rejected candidates' failure slices.)
- Whole-file edges: empty file -> empty answer; single LF -> "1";
  only-LFs; empty last line (two trailing LFs); empty first line;
  spaces-only line.
- Public examples, byte-identical (`cmp`) via the real entrypoint
  with `python3 -P -s` and env dirs, each run twice (deterministic):
  ex1-brief 0.019 s, ex2-brief 0.018 s, ex3-corners 0.020 s,
  p1-practice 0.086 s wall (cap 10 s), p2-lines 0.407 s wall
  (cap 12 s). In-process solve: p1 0.054–0.072 s, p2 0.292–0.352 s.
  At the slowest grader pace seen (4.4x) that is ~0.4 s and ~1.8 s —
  far inside caps.
- Synthetic worst cases: 500k short quoted lines 0.372 s; 500k empty
  lines 0.168 s; 1,000,000-byte line with ~70k quotes+commas 0.003 s;
  35,000 quoted stretches 0.003 s; ~8.4 MB mixed quoted records
  0.343 s. First-line counts cross-checked against the oracle.

## File review 1 — compliance vs RULES.txt

`main.py` at root, no `main.ts`; stdlib only (`os`); reads only the
input dir's `.in` file, writes only the matching `.out`; prints
nothing; no network, no recursion, no environment secrets; LF-only
splitting with exactly the final empty piece dropped; plain decimal
+ LF per line; deterministic. LICENSE (MIT) at root. Repo created
after the bounty opened (2026-12-29). No binary/minified/generated
files.

## File review 2 — entry-file contents

Read `main.py` end to end after the second editing pass: docstring
states the scanner and the parity argument; `count_fields` fast path
and even-piece counting match the oracle-tested code; `solve` handles
empty data and the trailing-LF rule; `main` honours
`MAKEFUN_INPUT_DIR`/`MAKEFUN_OUTPUT_DIR` with `/input`/`/output`
fallbacks, creates the output dir, writes bytes once. No leftover
debug, no prints, no unused imports.

## File review 3 — README / LICENSE / badges

README carries the three live make.fun badges for this slug (bounty,
rank, reward for `bento14/csv-column-count-3d3d3f78`), the bounty
link, an accurate description of the method and evidence, and the
make.fun referral footer. No placeholders. LICENSE is the full MIT
text naming bento14. CANDIDATES.md (this file) records why+skill,
fee evidence, 3x analysis, candidate comparison, test numbers and
the three reviews.
