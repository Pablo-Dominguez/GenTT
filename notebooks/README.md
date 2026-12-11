# Notebooks

These are snapshots of the exploratory notebooks written during the prototype phase
(2023–2024). They are kept **as historical records, not as executable documentation**: none of
them is executed in CI, and several need dependencies or licences that a clean clone does not
have.

| Notebook | Original path | What it does | Extra requirements |
| --- | --- | --- | --- |
| [`ga_exploration.ipynb`](ga_exploration.ipynb) | `schedule_solver_GA.ipynb` (research branch, Dec 2023) | the genetic-algorithm design notebook: genotype/phenotype classes, `ChromoInit`, `PopInit`, `Population.evolve` | none |
| [`../models/m001.ipynb`](../models/m001.ipynb) | `models/m001.ipynb` | model 0: build, solve, inspect the solution as a sparse tensor and a 3-D scatter | `gurobipy` + licence, `tensorflow`, `plotly` |
| [`../models/testing.ipynb`](../models/testing.ipynb) | `models/testing.ipynb` | scratch pad used while iterating on model 0 | `gurobipy`, `loguru` |
| [`../ETL/etl.ipynb`](../ETL/etl.ipynb) | `ETL/etl.ipynb` | interactive inspection of the parsed instance | none (run from `ETL/`) |
| [`../testing/test001.ipynb`](../testing/test001.ipynb) | `testing/test001.ipynb` | first end-to-end smoke test of parser + ETL | `numpy` |

## About `ga_exploration.ipynb`

This is the last state of the design work on the genetic algorithm before the project paused.
It is **incomplete and partly broken** — the `Course.__init__` call in the data-generator cell
passes arguments in the wrong order, `Schedule.fitness_function()` is called but never
defined, and several cells are cut mid-statement. It is included because it shows the
reasoning that [docs/04-ga-approach.md](../docs/04-ga-approach.md) later turned into a
coherent specification, and because the class skeleton it sketches (genotype of
`(course, instructor, classroom, timeslot)` genes, phenotype with annotated assignments) is the
one the draft in [`drafts/ga/`](../drafts/ga/) formalises.

Read [docs/04](../docs/04-ga-approach.md) instead if you want the design; read this notebook if
you want to see how it was arrived at.

## Running notebooks locally

```bash
python -m pip install jupyterlab
# for the solver-backed notebooks only:
mamba env create -f ../genTT-env.yml && mamba activate gentt-env
mamba install tensorflow plotly loguru    # notebook-only extras
```

`models/m001.ipynb` and `models/testing.ipynb` import `from m001 import …`, so they must be
run with `models/` as the working directory (or after installing the repository). This is one
of the rough edges documented in [docs/06-limitations.md](../docs/06-limitations.md).
