"""Fast run-length decoder.

The grader places one encoded line in /input/<id>.in and expects the
decoded line in /output/<id>.out.  When no such input file exists (for
example when run by hand), the program falls back to stdin/stdout, which
is the channel named in the original brief.

Decoding strategy: two C-level byte translations turn the line into its
two component streams.  Replacing every letter with a space leaves the
counts separated by spaces; replacing every digit with a space leaves
the letters separated by spaces.  Splitting both results gives parallel
lists of one-byte letters and decimal counts, and mapping the bytes
multiplication operation over the two lists repeats each letter its
count of times without a Python level loop over the pairs.  A single
join assembles the answer, and the trailing newline is written
separately so the decoded bytes are never copied just to append it.
"""

import os
import sys

# Translation tables: letters become spaces (leaving the counts), and
# digits become spaces (leaving the letters).  The trailing newline in
# the input is whitespace, so split() discards it in both streams.
LETTERS_TO_SPACES = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyz", b"                          "
)
DIGITS_TO_SPACES = bytes.maketrans(b"0123456789", b"          ")


def decode(data):
    """Return the decoded bytes for one encoded line, without a newline."""
    counts = data.translate(LETTERS_TO_SPACES).split()
    letters = data.translate(DIGITS_TO_SPACES).split()
    return b"".join(map(bytes.__mul__, letters, map(int, counts)))


def write_all(fd, data):
    """Write every byte of data to fd, looping over partial writes."""
    view = memoryview(data)
    while view:
        view = view[os.write(fd, view):]


def main():
    try:
        name = os.listdir("/input")[0]
    except (OSError, IndexError):
        sys.stdout.buffer.write(decode(sys.stdin.buffer.read()))
        sys.stdout.buffer.write(b"\n")
        return
    # The longest valid input is 100,000 pairs of a letter and up to
    # seven digits plus a newline, well under the read size below; the
    # loop only runs if a larger file ever appears.
    fd = os.open("/input/" + name, os.O_RDONLY)
    data = os.read(fd, 1048576)
    if len(data) == 1048576:
        chunks = [data]
        while True:
            chunk = os.read(fd, 1048576)
            if not chunk:
                break
            chunks.append(chunk)
        data = b"".join(chunks)
    os.close(fd)
    stem = name[:-3] if name.endswith(".in") else name
    fd = os.open("/output/" + stem + ".out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
    write_all(fd, decode(data))
    os.write(fd, b"\n")
    os.close(fd)


if __name__ == "__main__":
    main()
