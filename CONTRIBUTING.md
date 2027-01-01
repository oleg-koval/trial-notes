# Contributing

For [support](SUPPORT.md) or a bug, start with a fictional example. For a change to the record format, discuss compatibility and removal of old data before coding. Follow the [code of conduct](CODE_OF_CONDUCT.md).

Branch from main. Add a test that would have caught the problem. Run `python3 -B -m unittest discover`, `ruff check trial-notes test_trials.py` and `ruff format --check trial-notes test_trials.py` with Ruff 0.17.6. Use `bash tools/check-package` to test the tracked files outside your working tree. Charter users can run `charter doctor` and `charter check` after inspecting `.charter/`.

Link the issue and explain what changed, how you verified it and which AI tools you used. No volunteer notes, identifiers or private logs in patches, examples or screenshots.
