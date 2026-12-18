"""JSON Cleanup Sprint: One Program, Perfect Output.

Writes a self-contained Node.js 22 program (standard library only)
to /output/entry.txt. That program reads a JSON array of objects
from stdin, keeps the first record for each id, sorts the survivors
by ascending numeric id, and writes the resulting JSON array to
stdout with every field preserved. Empty input gives empty output.
"""

import os
from pathlib import Path

# The entry text itself: one small Node program. A Map gives the
# first-wins dedupe in a single pass (Map keys use SameValueZero,
# so id 0 and -0 correctly count as the same id); insertion order
# is discarded afterwards by the numeric sort, so only the first
# record per id survives, exactly as the brief asks. The sort uses
# </> comparison rather than subtraction: for ids near the safe
# integer limits a difference can exceed 2^53 and round, while a
# direct comparison is exact for every safe integer, negatives
# included. Records are never rebuilt, so every field, nested
# value and key order is preserved byte-for-byte in meaning.
ENTRY_TEXT = """\
// Keep the first record per id, sort by ascending numeric id.
// Node.js 22, standard library only; input is always valid.
const fs = require("node:fs");

// Read stdin to EOF in one go, then parse the JSON array.
const records = JSON.parse(fs.readFileSync(0, "utf8"));

// One pass, first wins: a later duplicate id is dropped even
// when it carries different data.
const firstById = new Map();
for (const record of records) {
  if (!firstById.has(record.id)) firstById.set(record.id, record);
}

// True numeric order (negatives first), exact at the safe
// integer extremes where subtraction could lose precision.
const cleaned = [...firstById.values()].sort((a, b) =>
  a.id < b.id ? -1 : a.id > b.id ? 1 : 0
);

// One compact JSON array on stdout; [] in, [] out.
process.stdout.write(JSON.stringify(cleaned) + "\\n");
"""


def output_path() -> Path:
    """Where the harness expects the entry, with a local fallback."""
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if override:
        return Path(override) / "entry.txt"
    return Path("/output/entry.txt")


def main() -> None:
    text = ENTRY_TEXT.strip()
    # Gate: UTF-8 text of 1 to 1000 characters, not only whitespace.
    assert 1 <= len(text) <= 1000, f"entry is {len(text)} characters"
    target = output_path()
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text + "\n", encoding="utf-8")
    except OSError:
        target = Path("entry.txt")
        target.write_text(text + "\n", encoding="utf-8")
    print(text)
    print(f"\n[{len(text)} characters -> {target}]")


if __name__ == "__main__":
    main()
