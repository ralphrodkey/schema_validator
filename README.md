# schema_validator
Schema validator as a Python learning exercise

Each Python file can be run as a standalone script:
```
$ uv run 3_better_feedback.py
```

Or as a suite of tests:
```
$ uv run pytest 3_better_feedback.py
```

The Python files represent iterations in implementation complexity:
- 1_mvp.py: Just enough to prove that the algorithm works.
- 2_basic_feedback.py: Stops when it encounters an error and prints an explanation of the error.
- 3_better_feedback.py: Processes all input data and returns a list of all errors that were detected. Includes `jq`-style paths.