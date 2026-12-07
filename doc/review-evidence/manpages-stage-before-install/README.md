# devtools: preserve previous manpages if generation fails

Release source `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `38110805d8a48ccee85772278d278b64229e5d61`.

Mac ARM64, Python 3.9.6. The same four tests went from 2/4 to 4/4. Stock updated the first page before a later child error and also reported success when a child omitted its page. The candidate preserved the old files in both cases. The same-path retry generated both pages. The partial-build flag, missing-binary refusal, unrelated page and existing mode checks passed.

Run `python3 test/util/gen_manpages_test.py -v`. Copy just that test to the base for the comparison.

The run used executable fixtures for command versions and `help2man`. No release binaries or real help2man rendering ran. The install step replaces individual files after generation. It is outside the tested failure boundary.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
