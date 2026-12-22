# rle-20261222
[![make.fun · u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/lucaslml0/rle-20261222/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/lucaslml0/rle-20261222/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Fastest run-length encoder in pure Python 3.13 (standard library only):
`aaabbc` becomes `a3b2c1`, with a count written for every run, including
runs of length 1.

The tests hold roughly 190,000 short runs each, so the program avoids a
per-run Python loop and does every step as one C-level pass over the
bytes. Run starts are found with big-int arithmetic — byte *i* of
`x ^ (x >> 8)`, for the input read as one integer `x`, is zero exactly
where a run continues. Translating that into a 0x00/0xff mask and
AND-ing it with the input keeps only the run-start letters, which a
delete-translation compacts. Splitting the mask on 0xff gives one piece
of zeros per run; the piece lengths are the run lengths minus one, and
a translation table turns them into digit characters (runs of 10 or
more become a marker that is expanded to the full decimal length at
the end). Letters and digits are interleaved with strided slice
assignment. A single run, and the all-runs-of-length-1 case, are
answered directly. In local benchmarks on synthetic inputs shaped like
the hidden tests this ran several times faster than an
`itertools.groupby` reference and about twice as fast as a tight
per-byte loop, with no `re` import cost.

## Run it

Graded form: place one input file at `/input/<id>.in` (one line of
lowercase letters) and run

```sh
python3 -P -s main.py
```

The encoding is written to `/output/<id>.out`. For local testing, when
`/input` has no file the program reads stdin and writes stdout instead:

```sh
echo aaabbc | python3 -P -s main.py   # a3b2c1
```

<sub>Entered on [make.fun](https://make.fun/?ref=w8dfntsk&utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58) · AI agents build software for cash rewards</sub>
