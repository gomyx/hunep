# hunep

hunep checks Python code for mutable default arguments; this checker is one Python file with no dependencies.

It is a focused Python linter that finds mutable default arguments in function definitions, a well known source of surprising bugs.

Parses Python files with the ast module and reports function and lambda parameters whose default value is a list, dict, set or similar.

## Install

Clone `https://github.com/gomyx/hunep` and run the tool from that folder. It needs Python 3.10 or newer and nothing else: the whole tool is `main.py`.

## Usage

```sh
python3 main.py sample.py
```

Pass several files at once, or `-` to read standard input. To call it from your own code, import `check` from `main.py`: `check(text)` returns a list of `(line, message)` pairs.

Lint your Python files from the command line, and each risky default is reported by line with exit status 1.

## What it checks

It looks for one of the classic Python pitfalls: a default value that can be modified and is then shared between calls to the same function.

- A default that is a list, dict or set literal or comprehension, such as `tags=[]`.
- A default that calls `list()`, `dict()`, `set()`, `bytearray()`, `deque()`, `defaultdict()`, `OrderedDict()` or `Counter()`.
- Keyword-only parameters and lambdas are checked too.

## Options

| Option | Effect |
|---|---|
| `--json` | print one JSON object per finding |
| `--quiet` | print nothing; only set the exit status |
| `--max N` | stop after N findings |

## Example

Running it on the `sample.py` file in this repository prints:

- `sample.py:1: add_tag(): 'tags' defaults to [], shared by every call; use None`
- `sample.py:6: merge(): 'extra' defaults to set(), shared by every call; use None`
- `sample.py:6: merge(): 'seen' defaults to {}, shared by every call; use None`

## Exit status

`0` when nothing is found, `1` when there are findings, `2` when a file cannot be read.

## Use in CI

Run `python3 main.py <files>` as a build step. The job fails when hunep finds mutable default arguments in your Python code, and the log shows each file and line. Add `--json` if another tool reads the output.

## Design

- Findings are sorted by line, so two runs over the same input print the same report.
- Findings go to standard output and errors to standard error.
- No network access, no configuration file and no dependencies; flags only.

## FAQ

**Does it change my files?**
No. hunep only reads its input and never writes to it.

**Can it check many files at once?**
Yes. Pass them all on the command line; the exit status covers the whole run.

## Background

Python evaluates a default value once, when the def statement runs. Every call that leaves the argument out shares that one object, so changes pile up between calls. The usual fix is a None default and creating the object inside the function. Tuples, strings and numbers are immutable and are not reported.

## Limitations

It cannot see a mutable object passed in through a variable or a function call it does not know.

## License

MIT. See [LICENSE](LICENSE).
