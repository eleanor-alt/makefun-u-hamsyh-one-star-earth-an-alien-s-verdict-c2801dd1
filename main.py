"""One-Star Earth: An Alien's Verdict.

Writes a two-sentence one-star review of planet Earth, as filed by a
disappointed alien tourist, to ``entry.txt`` in the output directory.

The output directory is taken from the ``MAKEFUN_OUTPUT_DIR`` environment
variable when set, and defaults to ``/output`` otherwise.

The program guards the sealed gate before and after writing:

* the text is UTF-8, between 1 and 250 characters, and not only whitespace;
* it holds at most two sentences;
* the file is read back byte-for-byte and re-checked, so what the judge
  reads is exactly what was written.

Standard library only.
"""

import os
import re
import sys

# The review: one specific grievance (the spaceport shuttle that stops at
# every red light, excused as "rush hour") and then the verdict.
REVIEW = (
    "The shuttle from the spaceport stopped at every red light, and the "
    "driver called the delay 'rush hour' as though it were a local "
    "holiday. One star; the gift shop sold me a postcard of the planet "
    "I was already standing on."
)

MAX_CHARS = 250
MAX_SENTENCES = 2

# A sentence ends on a terminal mark (. ! ?) followed by whitespace or the
# end of the text. Semicolons and commas never end a sentence.
_SENTENCE_END = re.compile(r"[.!?]+(?:\s+|$)")


def count_sentences(text):
    """Return how many sentences *text* holds (0 for blank text)."""
    if not text.strip():
        return 0
    return len(_SENTENCE_END.findall(text.strip()))


def check_gate(text):
    """Check *text* against the sealed gate; return a list of problems."""
    problems = []
    if not text.strip():
        problems.append("text is blank or only whitespace")
    if len(text) > MAX_CHARS:
        problems.append(
            "text is %d characters, over the %d-character limit"
            % (len(text), MAX_CHARS)
        )
    if len(text) < 1:
        problems.append("text is empty")
    if "\n" in text or "\r" in text:
        problems.append("text holds a line break; the review must be one line")
    sentences = count_sentences(text)
    if sentences > MAX_SENTENCES:
        problems.append(
            "text holds %d sentences, over the %d-sentence limit"
            % (sentences, MAX_SENTENCES)
        )
    if sentences == 0 and text.strip():
        problems.append("text holds no sentence")
    return problems


def main():
    problems = check_gate(REVIEW)
    if problems:
        for problem in problems:
            print("gate refused: %s" % problem, file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")

    encoded = REVIEW.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(encoded)

    # Verify by reading the file back byte-for-byte and re-checking it.
    with open(path, "rb") as handle:
        read_back = handle.read()
    if read_back != encoded:
        print("gate refused: file read back differs from what was written",
              file=sys.stderr)
        return 1
    decoded = read_back.decode("utf-8")
    problems = check_gate(decoded)
    if problems:
        for problem in problems:
            print("gate refused after read-back: %s" % problem,
                  file=sys.stderr)
        return 1

    print("wrote %s (%d characters, %d sentences)"
          % (path, len(decoded), count_sentences(decoded)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
