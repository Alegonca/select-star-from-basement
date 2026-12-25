# Contributing

A case is five files: the request in `cases/NNN-slug.md`, written as a person would ask it
and never naming tables, and in `.gm/` a reference query, the naive query that falls into
the trap, a recount in plain Python and a file of hints. A sixth, optional file plants rows
in a throwaway copy of the database, so that an answer that is right only by luck is
refused. [CLAUDE.md](CLAUDE.md) has the full format and the rules of voice.

The records are invented by `make_records.py`. If a case needs something they do not hold, add it
there and run `uv run make_records.py`; every other case still has to stand. Keep everything
invented: countries, firms, people and amounts. No name may belong to a real place, company or person, and
the jokes are about the ventures and the regulars, who are as invented as the ventures, never about real people.

Before sending a change:

```sh
uv run check.py NNN .gm/NNN.sql        # CORRECT
uv run check.py NNN .gm/NNN.trap.sql   # WRONG
uv run check.py --data                 # every case, drill and orientation step stands
uv run check.py --shadows              # no PROBLEM
uv run simulate.py --walk              # every lesson can still be completed
uv run simulate.py                     # after changing lessons or input handling
```

The same checks run on Linux, Windows and macOS in
[.github/workflows/check.yml](.github/workflows/check.yml). Please do not paste the contents of `.gm/`, expected rows or a solution's output
into issues or pull requests.

By sending a change you agree that it is published under the same licences as the rest of the
game: see [LICENSE](LICENSE).

## About `.gm/`

`.gm/` holds the solutions, the hints and the checks behind each case. They are in the
repository because the game needs them to mark your answers. Nothing stops you opening the
folder; it only spoils the cases. That is the honour system.

## The pictures

The screenshots are real game output, drawn as SVG by `uv run docs/make_screens.py` from the
sessions saved in `docs/captures/`. Where a picture shows a result table, it is cut to its
first rows. The building in `docs/art/` is made of the sketches in `world.py`, by the same script.
