# Working on this repo

This repo is a starter kit and course for running Claude Code at high volume safely: safety hooks first,
then no permission prompts, proof for every "done", and many sessions at once. It is plain Python 3 and
shell with no dependencies.

## Where to go

| Task                   | Go to                            | Read first                                 |
| ---------------------- | -------------------------------- | ------------------------------------------ |
| Understand the method  | [README.md](README.md)           | [docs/](docs/README.md)                    |
| Change a safety hook   | [starter/hooks/](starter/hooks/) | [tests/test_floor.py](tests/test_floor.py) |
| Change the installer   | [install.sh](install.sh)         | the header comment in it                   |
| Change a helper script | [scripts/](scripts/)             | its header comment                         |
| Change the course      | [course/](course/README.md)      | [docs/](docs/README.md)                    |
| Change the demo        | [demo/](demo/README.md)          | [demo/SOLUTION.md](demo/SOLUTION.md)       |
| Change a README panel  | [assets/](assets/hero.svg)       | the alt text beside it in [README.md](README.md) |
| Licence terms          | [LICENSE](LICENSE)               | [LICENSE-docs](LICENSE-docs)               |

## Rules

- Every hook change comes with must-block and must-allow tests from a real case. Run
  `python3 -m unittest discover -s tests` before you open a pull request.
- No secrets in any file, test fakes included: build key-shaped test strings at run time.
- Keep every doc generic: no real names, companies, paths or account ids.
- Model names go stale. Any model named in a doc carries the date it was checked.
