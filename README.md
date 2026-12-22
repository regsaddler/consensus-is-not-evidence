# Consensus Is Not Evidence of Independence

**Five reports say the bridge is open. How many independent checks were there?**

The radio cites a bulletin. The map quotes a feed that cites the same
bulletin. A digest cites both. Count the reports and you get five. Follow
the citations and you reach one bulletin. The number of eyewitnesses is
still unknown.

Here's what the first example prints:

```text
bridge-open | reports: 5 | declared roots: 1 | ONE_DECLARED_ROOT
  bulletin <- ada, ben, cam, dev, eve
Neither accuracy nor independence is established.
```

## Follow the reports

Run from the repository root with Python 3.13 or 3.14. No extra packages are needed:

```sh
python3 -IB trace_sources.py examples/echo.json
python3 -IB trace_sources.py examples/separate.json
```

Now run `python3 -IB trace_sources.py examples/gap.json`. The feed lists
no origin, so the tool flags Ben and Cam and exits with code 1. Cam's
other citation still leads to the radio.

| Example | Reports | Declared roots | Result |
| --- | ---: | ---: | --- |
| [Echo](examples/echo.json) | 5 | 1 | All paths end at one bulletin. |
| [Separate](examples/separate.json) | 5 | 5 | No shared root is listed. |
| [Gap](examples/gap.json) | 3 | 1 | Two reports depend on a feed of unknown origin. |

The first two files keep the claim, reporters and immediate citations
identical. Only the declared lineage changes. Different labels do not
prove independent observations. A single bulletin might be right; all
five sources might be wrong. The examples are fictional, not travel advice.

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

## Two related checks

- **Boundary Snapshot**: two release logs have identical counts. Which one says yes?
- **Decision Diff**: a source goes missing. Which decisions depended on it?

## License

The [MIT License](LICENSE) covers the code, tests, examples and documentation.
Use of the Difference Theory name or logo does not imply endorsement.

[Report a concern](SECURITY.md) · [Difference Theory](https://differencetheory.com/)
