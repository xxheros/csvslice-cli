# csvslice-cli

A small command line tool that reads a CSV file, keeps the rows matching one
`column=value` filter, and prints only the columns you ask for. Everything is
built on the Python standard library, so Python 3.10+ is the only requirement.

I wrote this while learning how `csv.DictReader` behaves with short rows and
padding whitespace, so the code stays deliberately small.

## What it does

- Reads the header once and validates every `--columns` name against it.
- Supports one exact-match predicate: `--where column=value`.
- Empty cells never match a predicate unless the requested value is empty too.
- Prints to stdout by default; `--out FILE` writes the result instead.
- `--count` prints only the number of matching rows.

## Usage

```console
$ PYTHONPATH=src python -m csvslice endpoints.csv --where status=active --columns id,name
id,name
7,rpc-eu-west
9,rpc-us-east

$ PYTHONPATH=src python -m csvslice endpoints.csv --where status=active --count
2
```

Columns come out in the order you list them, not the order in the file.

## Exit codes

- `0` the slice was written or counted.
- `1` the input file could not be read or the output could not be written.
- `2` the predicate or column list was rejected.

## Edge cases I hit

- A predicate without `=` exits with code 2 and a short message.
- Unknown column names are reported together, not one at a time.
- Rows shorter than the header get empty strings for the missing cells.
- A missing input file exits with code 1 instead of a traceback.

## Tests

```console
python -m unittest discover -s tests -v
```

Still missing: multiple predicates, `!=`, and reading from stdin.
