"""Fastest Run-Length Encoder entry for make.fun.

Reads the single file in /input/<id>.in (one line of lowercase letters,
e.g. aaabbc) and writes its run-length encoding to /output/<id>.out
(a3b2c1).  If /input has no file (local testing), reads stdin and
writes stdout instead.

Approach: the hidden tests hold roughly 190k short runs each, so a
per-run Python loop is the bottleneck.  Instead, every step below is
a single C-level pass over the bytes:

1. Run starts are found with big-int arithmetic: for the input read
   as one big-endian integer x, byte i of ``x ^ (x >> 8)`` is
   ``data[i] ^ data[i-1]`` (and data[0] itself for i = 0), so it is
   zero exactly where a run continues.
2. Translating that to 0x00/0xff gives a mask.  AND-ing it with the
   input keeps only run-start letters; deleting the zero bytes
   compacts them into the sequence of run letters.
3. Splitting the mask on 0xff yields one piece of zeros per run,
   whose lengths are the run lengths minus one.  Mapping those
   lengths through a translation table turns runs of up to 9 into
   their digit character and longer runs into a 0xff marker.
4. Letters and digits are interleaved with strided slice assignment,
   then each marker (a run of 10 or more, rare in these tests) is
   replaced by its full decimal length in one join.

Two shortcuts cover the extreme cases: a single run is answered
directly, and if every run has length 1 the answer is just the input
interleaved with '1' characters.  No ``re`` import is needed.
"""

import os
import sys

# Byte value -> 0x00 if zero, else 0xff.
MASK_TABLE = b"\x00" + b"\xff" * 255
# Run length minus one (0..8) -> digit '1'..'9'; 9 or more -> marker.
DIGIT_TABLE = b"123456789" + b"\xff" * 247


def encode(data):
    n = len(data)
    if n == 0:
        return b""
    if data == data[:1] * n:
        # One run covering the whole line.
        return data[:1] + str(n).encode()

    x = int.from_bytes(data)
    diff = (x ^ (x >> 8)).to_bytes(n)
    if b"\x00" not in diff:
        # Every run has length 1: interleave letters with '1'.
        out = bytearray(b"1" * (2 * n))
        out[::2] = data
        return bytes(out)

    mask = diff.translate(MASK_TABLE)
    letters = (x & int.from_bytes(mask)).to_bytes(n).translate(
        None, delete=b"\x00"
    )

    # mask starts with 0xff (first letter), so the first split piece
    # is empty and the rest hold one zero-run per run of letters.
    lengths = list(map(len, mask.split(b"\xff")))
    del lengths[0]
    runs = len(lengths)

    try:
        digits = bytes(lengths).translate(DIGIT_TABLE)
    except ValueError:
        # Some run is longer than 255.  Take the low byte of each
        # length from a C array, then force the marker wherever a
        # higher byte is nonzero so long runs are fixed below.
        from array import array

        raw = array("I", lengths).tobytes()
        if sys.byteorder == "little":
            low, highs = raw[::4], (raw[1::4], raw[2::4], raw[3::4])
        else:
            low, highs = raw[3::4], (raw[2::4], raw[1::4], raw[0::4])
        digit = int.from_bytes(low.translate(DIGIT_TABLE))
        marker = 0
        for high in highs:
            marker |= int.from_bytes(high.translate(MASK_TABLE))
        digits = (digit | marker).to_bytes(runs)

    out = bytearray(2 * runs)
    out[::2] = letters
    out[1::2] = digits
    if b"\xff" not in out:
        return bytes(out)

    # Replace each marker with the run's full decimal length.  The
    # marker for run i sits at position 2*i + 1.
    s = bytes(out)
    parts = []
    last = 0
    pos = s.find(b"\xff")
    while pos != -1:
        parts.append(s[last:pos])
        parts.append(str(lengths[pos // 2] + 1).encode())
        last = pos + 1
        pos = s.find(b"\xff", last)
    parts.append(s[last:])
    return b"".join(parts)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read().rstrip(b"\r\n")
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        try:
            fh = open(os.path.join(out_dir, out_name), "wb")
        except OSError:
            os.makedirs(out_dir, exist_ok=True)
            fh = open(os.path.join(out_dir, out_name), "wb")
        with fh:
            fh.write(encode(data) + b"\n")
    else:
        data = sys.stdin.buffer.read().rstrip(b"\r\n")
        sys.stdout.buffer.write(encode(data) + b"\n")


main()
