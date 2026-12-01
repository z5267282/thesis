# Backend

The backend is run as a Flask server. Python3.13 is required to run the tool.

## Installation and Starting

Run the the setup script in the [project root](../setup). This will run the
[backend setup script](./setup). Following installation, run this command to
start the server.

```sh
./start
```

## Code Quality

### Testing

The virtual environment needs to first be activated before tests are run.

```sh
. .venv/bin/activate
```

Thereafter the tests can be run like so.

```sh
pytest
```

Coverage can be generated like so.

```sh
./cov
```

By default, this also runs tests involving `execute` which are not included in
test coverage. Add the following flag to prevent this.

```sh
./cov -n
```

A helper script can be run afterwards to check on the commandline whether
coverage sits at 100%.

```sh
python check_coverage.py
```

#### Separate Execute Test Structure & Function Calls

Tests are split by whether they involve `execute` (and subsequently
`sys.settrace`), and all other logic. This is because of a [known issue with Pytest Coverage](https://coverage.readthedocs.io/en/7.18.0/trouble.html).

The test suite `tests/function_calls`, however does not make this
distinguishment.

#### Test Linting

`lint/` contains shell scripts which perform linting checks on test files.

| file           | check                                                                                                                                             |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| `func-in-file` | Check a test has a primary function named after its filename. Not applicable for files which test multiple functions from a module                |
| `prefix`       | find all common prefixes in test names. Common prefixes are an indicator of an unnecessarily long filename (eg. the directory is in the filename) |

### PEP 8

Note this is different to code linting according to [PEP 8 guidelines](https://peps.python.org/pep-0008/).  
To check for PEP 8 compliance the following command can be run.

```sh
./pep8-lint -c
```

To edit in-place, run the command without the `-c` flag.
