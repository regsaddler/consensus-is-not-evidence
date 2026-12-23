# Consensus Is Not Evidence of Independence

![Five reports trace back to one bulletin. How many independent checks of the bridge were there?](assets/cover.png)

**The radio and the map both say the bridge is open.** The radio cites
a bulletin, while the map quotes a feed. Follow the feed one step further
and you're back at the bulletin.

All five reports lead to the same source. The citations tell you who
repeated the news, but not who saw the bridge.

## Follow the reports

Run from the repository root with Python 3.13 or 3.14. No extra packages are needed:

```sh
python3 -IB trace_sources.py examples/echo.json
```

```text
bridge-open | reports: 5 | declared roots: 1 | ONE_DECLARED_ROOT
  bulletin <- ada, ben, cam, dev, eve
Neither accuracy nor independence is established.
```

## Change the sources, keep the story

The second example leaves the claim, reporters and immediate citations
alone but lists each outlet as an origin.

```sh
python3 -IB trace_sources.py examples/separate.json
```

What if the feed's origin is unknown? In the third example the tool flags
Ben and Cam even though Cam's other citation still leads to the radio.
Expect exit code 1.

```sh
python3 -IB trace_sources.py examples/gap.json
```

| Example | Reports | Declared roots |
| --- | ---: | ---: |
| [Echo](examples/echo.json) | 5 | 1 |
| [Separate](examples/separate.json) | 5 | 5 |
| [Gap](examples/gap.json) | 3 | 1 |

**Five different labels don't prove five independent observations.**
A single bulletin might be right. All five sources might be wrong.
The examples are fictional, not travel advice.

## Read the graph

One file describes one claim. The JSON schema has three fields:

- `claim`: a label. The tool assumes the reports address the same claim.
- `reports`: a map from each reporter to one immediate source.
- `sources`: a map from each source to its parent labels. Use `[]` for a
  declared origin and `null` when the origin is unknown.

Only reachable roots count. Two paths from one report to the same root
count once. Overlapping paths across reports are shown even when another
branch is missing. The tool does not inspect source content or discover
unreported links. An omitted citation can make a graph look disjoint.

Start each label with a letter from a to z. Use only lowercase a to z,
digits, underscores or hyphens, up to 48 characters. A file can contain
128 reports and 128 sources in 128 KiB of UTF-8 JSON. Duplicate keys or
edges, undefined references and cycles anywhere in the file fail validation.

Add `--json` for deterministic output. Exit 0 means each path ends at a
declared source, 1 means at least one path ends in an unknown, and 2 means
invalid input.

## Check it

```sh
python3 -B -m unittest discover -s tests -v
```

The tests check the root-to-reporter mapping, including the case where a
digest cites two outlets that repeat the same source. Run from the project
root so the test runner can find the examples.

## Related checks

- [Boundary Snapshot](https://github.com/regsaddler/boundary-snapshot) · Two release logs agree on all twelve counts. Why does one say yes and the other no?
- [Decision Diff](https://github.com/regsaddler/decision-diff) · The photo terms disappeared. Does the layout need another review?
- [Chief of Staff Lite](https://github.com/regsaddler/chief-of-staff-lite) · Two yes votes hide a change in the approval rule. Does each role still have an independent veto? Try one yes instead.
- [Semantic Entropy: the failed extension](https://github.com/regsaddler/semantic-entropy#the-failure-up-front) · In one recorded test, the models agreed on a stale answer.

## License

The [MIT License](LICENSE) covers the code, tests, examples, cover art and documentation.
Use of the Difference Theory name or logo does not imply endorsement.

[Report a concern](SECURITY.md) · [Difference Theory](https://differencetheory.com/)
