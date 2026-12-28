"""CSV column count by the brief's scanner, one count per input line.

Scanner (per line, flag starts off): a double-quote toggles the flag,
except a double-quote immediately followed by another while the flag is
on consumes both as one literal quote and leaves the flag on. A comma
while the flag is off is a field boundary; the field count is the number
of boundaries plus one.

This program works on raw bytes. Only three byte values mean anything:
LF (0x0A) ends a line, comma (0x2C) and double-quote (0x22) drive the
scanner. In valid UTF-8 those bytes never occur inside a multibyte
character, so every other character -- emoji, BOM, NUL, vertical tab,
U+2028, look-alike commas and quotes -- is inert payload, exactly as
the brief requires. No decoding, no splitlines, no csv module.

Counting uses quote parity instead of a per-character loop. Splitting a
line at every double-quote gives pieces that alternate outside/inside:
piece 0 is outside, piece 1 inside, and so on. The doubled-quote rule
does not disturb this: a doubled pair inside quotes toggles the flag
twice with no comma between the two quotes, which is the same net
effect as consuming both as a literal, and the empty piece between
them contributes no commas. A doubled pair outside quotes is just an
open immediately followed by a close. So the boundary commas are
exactly the commas in the even-indexed pieces. (Verified against a
literal scanner oracle on every string up to length 12 over a small
alphabet plus randomized differential tests; see CANDIDATES.md.)

Lines without any double-quote take a fast path: one C-level count.
Everything else is split/count in C as well, so the Python-level loop
runs once per line, never once per character, and there is no
recursion -- a 1,000,000-byte line with 69,999 quotes is fine.
"""

import os


def count_fields(line: bytes) -> int:
    """Field count of one line (without its LF) under the scanner."""
    if b'"' not in line:
        return line.count(b",") + 1
    total = 1
    # Even-indexed pieces lie outside quotes; odd ones inside.
    for piece in line.split(b'"')[::2]:
        total += piece.count(b",")
    return total


def solve(data: bytes) -> bytes:
    """Answer bytes for a whole input file.

    Every line ends with an LF, the last one too, and no further line
    follows it -- so splitting on LF and dropping the final empty
    piece yields exactly the lines, including empty first/last lines
    (a file ending in two LFs has an empty last line). An empty file
    has no lines and yields an empty answer.
    """
    if not data:
        return b""
    lines = data.split(b"\n")
    if lines[-1] == b"":
        lines.pop()
    counts = [count_fields(line) for line in lines]
    return ("\n".join(map(str, counts)) + "\n").encode("ascii")


def main() -> None:
    # The grader mounts one input file at /input/<id>.in and expects
    # /output/<id>.out; grade-local --driver process passes the same
    # directories through these variables instead. Nothing is printed,
    # so the stdout cap cannot be approached.
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(name for name in os.listdir(input_dir)
                   if name.endswith(".in"))
    name = names[0]
    with open(os.path.join(input_dir, name), "rb") as handle:
        data = handle.read()
    answer = solve(data)
    os.makedirs(output_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(output_dir, out_name), "wb") as handle:
        handle.write(answer)


if __name__ == "__main__":
    main()
