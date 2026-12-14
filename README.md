# Grey Aggregate Production Planning

A Python desktop application for evaluating **Chase** and **Level** production plans when demand, productivity, and costs are known only within intervals. It uses interval grey arithmetic, possibility-based comparisons, and minimax regret ranking to evaluate workforce alternatives.

The calculation report shows how the application moves from demand and productivity intervals to a workforce decision. You can inspect rejected candidates, compare cost intervals, and rerun a case with different decision thresholds.

[Quick start](#quick-start) · [Numerical examples](#numerical-examples) · [Strategies](#how-the-strategies-work) · [Inputs](#input-reference) · [Reproducibility](#reproducing-and-comparing-runs) · [Troubleshooting](#troubleshooting)

## Features

- Enter demand by period and specify interval estimates for productivity and cost rates.
- Evaluate every integer workforce level within the calculated bounds.
- Adjust the Chase threshold α, the Level threshold β, and the Level overtime limit.
- Inspect hiring, layoffs, production, personnel costs, and total cost intervals.
- Track overtime, inventory, and backorders in the Level strategy.
- Save and reload JSON projects, including the displayed calculation report.
- Explore grey number operations, possibility comparisons, and regret ranking through the desktop interface.

## Quick start

### Requirements

Use Python 3 with Tkinter and a graphical desktop. Keep the five Python modules listed under [Repository layout](#repository-layout) in the same directory. The grey arithmetic and comparison modules are part of the project, not standard Python packages.

1. Select **Code → Download ZIP** on GitHub and extract the archive, or clone the repository.
2. Open a terminal in the directory containing `main_app.py`.
3. Check that Tkinter opens a test window:

   ```bash
   python -m tkinter
   ```

4. Close the test window. If the repository includes a `requirements.txt` file, install its dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Start the application:

   ```bash
   python main_app.py
   ```

Use `python3` on macOS or Linux, or `py` on Windows, if that is how you launch Python. Use the same interpreter for every command.

### Run your first plan

1. In the left panel, expand **Grey POM → Grey aggregate planning**.
2. Select **Level strategy**, then click **Load Project**.
3. Open `level_example.json` from the examples directory. If you do not have the file, save the [Level example below](#level-example) under that name.
4. Confirm that β is `0.55` and maximum overtime is `100` production units per period.
5. Click **Run (Level)**. Look for the workforce candidates in Step 1, the terminal checks in Step 2, and the selected plan or rejection message in Step 3.
6. To try Chase, select **Chase strategy**, load a Chase project, check α, and click **Run (Chase)**.

To create a case manually, enter a period and its demand interval, click **Add Period**, and repeat in chronological order. Complete the parameter and cost fields before running the selected strategy. Use **Save Project** to preserve the case under a new filename.

## Numerical examples

The examples below use the same demand, productivity, initial workforce, and common cost rates. Copy each JSON block into a separate UTF-8 `.json` file. The two strategies have different decision rules and cost components, so equal inputs do not imply equal costs.

### Level example

`examples/level/level_example.json`

```json
{
  "periods": [
    {"period": "1", "demand": "[100,120]"},
    {"period": "2", "demand": "[180,200]"}
  ],
  "params": {
    "W0": "3", "I0": "0", "B0": "0", "P": [50, 85],
    "beta": 0.55, "ot_limit": 100
  },
  "costs": {
    "C_reg": [10, 14], "C_pers": [1000, 1100],
    "C_hire": [380, 410], "C_fire": [590, 620],
    "C_ot": [15, 18], "C_hold": [1, 2], "C_back": [5, 7]
  }
}
```

**Check the first calculation:** average demand is `[140,160]`. Dividing by productivity `[50,85]` gives a workforce requirement of `[140/85,160/50]`. Rounding each endpoint upward gives candidates **2, 3, and 4**. Each is evaluated over both periods, not independently in each period.

### Chase example

`examples/chase/chase_example_01.json`

```json
{
  "periods": [
    {"period": "1", "demand": "[100,120]"},
    {"period": "2", "demand": "[180,200]"}
  ],
  "params": {
    "W0": "3", "I0": "0", "B0": "0", "P": [50, 85],
    "alpha": 0.65
  },
  "costs": {
    "C_reg": [10, 14], "C_pers": [1000, 1100],
    "C_hire": [380, 410], "C_fire": [590, 620]
  }
}
```

**Check the candidate list:** the first period should evaluate workforce levels `2, 3`, and the second should evaluate `3, 4`. To test that the application also checks interior values, change the first demand interval to `[100,240]` and rerun. The first candidate list should now be `2, 3, 4, 5`.

## How the strategies work

### Methodological background

An interval grey number `[L,U]` represents a quantity bounded by a lower value `L` and an upper value `U`. A known value `x` can be represented as `[x,x]`. The program propagates these bounds through grey arithmetic instead of replacing each uncertain input with its midpoint.

In the report, `P(Q>D)` denotes a **degree of possibility** from the grey comparison module, not a probability estimated from observations. The input field `P` has a different meaning: it is the productivity interval per worker per period.

| Decision | Chase | Level |
|---|---|---|
| Workforce | May change each period | Constant over the horizon |
| Candidate bounds | Period demand divided by productivity | Average demand divided by productivity |
| Decision threshold | α for capacity acceptance | β for balance classification and terminal feasibility |
| Cost comparison | Per period | Entire planning horizon |
| Workforce adjustment | Relative to the preceding workforce | Once, relative to the initial workforce |
| Overtime, inventory, backorders | Not modeled in the period decision | Tracked each period |

### Chase strategy

1. Divide the current demand interval by the productivity interval. Round both endpoints upward and evaluate **every integer** between them, including both endpoints.
2. For each workforce `W`, calculate regular capacity `Q = W × P`. Accept the candidate only if `P(Q>D) > α`.
3. For accepted candidates, calculate personnel, regular production, hiring, and layoff costs. Regular production cost is based on demand, not full available capacity.
4. Rank the negated interval costs using minimax regret and select the first ranked alternative. Carry its workforce into the next period.
5. Sum the selected period costs to obtain the total cost interval.

**Forced choice:** if all candidates fail the capacity test, the application uses the upper workforce bound and flags the choice as forced. This does not mean the selected workforce passed the threshold. Check for this flag before interpreting the total cost.

### Level strategy

1. Divide average demand by productivity. Round each endpoint upward and evaluate every integer workforce in the resulting range.
2. For each candidate, calculate the initial workforce adjustment and regular production. Keep that workforce fixed throughout the horizon.
3. Calculate the pre-overtime balance `A = opening inventory − opening backlog + regular production − demand`.
4. Set overtime to `min(ot_limit, max(0, −lower(A)))` and calculate the net balance `N = A + overtime`. Overtime is measured in production units, not labor hours. Subcontracting is not modeled.
5. If `N = [0,0]`, both inventory and backlog are zero. Otherwise, `P(N>0) ≥ β` selects inventory and `P(N>0) < β` selects backlog. Keep only the nonnegative part of the selected quantity and carry it into the next period.
6. Retain a workforce only if the final backlog `B` satisfies `P(B>0) < β`. Add one-time hiring or layoff costs and all period costs for each retained workforce.
7. If multiple candidates remain, rank their original horizon cost intervals from largest to smallest using minimax regret and select the last alternative. If none remain, the report states that no plan was selected.

**Threshold boundaries matter.** Equality fails the Chase capacity test, selects inventory for a nonzero Level balance, and fails the Level terminal test. Although `α = 1` is a valid input, no possibility value can exceed 1, so every Chase period will require a forced choice.

## Input reference

Use consistent production, time, and currency units across a project. Enter interval endpoints in ascending order. Use positive productivity bounds because the calculation divides by productivity.

| JSON field | Meaning | Applies to |
|---|---|---|
| `periods[].period` | Period identifier, in processing order | Both |
| `periods[].demand` | Demand interval, e.g. `"[100,120]"` | Both |
| `W0` | Initial workforce, in workers | Both |
| `I0`, `B0` | Opening inventory and backlog, in production units | Level calculations; also stored in Chase projects |
| `P` | Production units per worker per period | Both |
| `alpha` | Capacity threshold, `0.5 < α ≤ 1` | Chase |
| `beta` | Balance and terminal threshold, `0.5 < β ≤ 1` | Level |
| `ot_limit` | Finite, nonnegative overtime output limit per period | Level |

### Cost intervals

| JSON field | Cost basis | Applies to |
|---|---|---|
| `C_reg` | Per unit of regular production | Both |
| `C_pers` | Per worker per period | Both |
| `C_hire` | Per worker hired | Both |
| `C_fire` | Per worker laid off | Both |
| `C_ot` | Per unit of overtime production | Level |
| `C_hold` | Per unit of ending inventory per period | Level |
| `C_back` | Per unit of ending backlog per period | Level |

## Reproducing and comparing runs

**Save Project** stores the inputs and the current report text in the JSON field `result`. A saved report may reflect an earlier calculation if you changed a field without rerunning. Always click **Run** after loading or editing a case, then save the new run under a distinct filename.

For each run, record the Git commit or release tag, Python version, strategy, input filename, and any parameters changed after loading. Keep the original example unchanged. When comparing strategies, verify that the period order, demand, productivity, starting workforce, and common cost rates match.

### Sensitivity analysis

Change one parameter at a time and compare more than the final cost:

| Experiment | Hold fixed | Inspect in the report |
|---|---|---|
| Increase α | Demand, productivity, and costs | Accepted workforce levels and forced choices |
| Vary β | Overtime limit and all other inputs | Balance classifications and terminal rejections |
| Reduce `ot_limit` | β and all other inputs | Overtime, ending backlog, and feasible workforce set |
| Widen demand intervals | Demand midpoints and cost rates | Candidate ranges and total cost intervals |

Keep both endpoints of each cost interval. A lower midpoint alone does not establish which plan the regret ranking will select.

## Repository layout

The following layout separates application code, example inputs, and optional supporting materials. The application can load a JSON project from any directory.

```text
Grey-Aggregate-Production-Planning/
├── main_app.py                  # Application entry point and navigation
├── grey_number_operation.py     # Interval grey arithmetic
├── grey_comparison.py           # Possibility comparison and regret ranking
├── grey_aggregate_chase.py      # Chase strategy and shared project form
├── grey_aggregate_level.py      # Level strategy and report
├── examples/
│   ├── chase/
│   │   └── chase_example_01.json
│   └── level/
│       └── level_example.json
├── sensitivity_analysis/        # Optional experiment inputs
├── screenshots/                 # Optional interface images
├── requirements.txt             # If third-party packages are needed
├── .gitignore
└── README.md
```

For paired cases, use the same instance identifier for both strategies, such as `chase_instance_02.json` and `level_instance_02.json`. For sensitivity experiments, include the varied value in the filename, such as `level_instance_02_beta_070.json`.

<!-- Uncomment the following section after uploading the corresponding images.
## Screenshots

### Main interface
![Navigation and planning workspace](screenshots/main_interface.png)

### Chase strategy
![Chase input form](screenshots/chase_strategy.png)
![Chase candidate evaluation and cost ranking](screenshots/chase_report.png)

### Level strategy
![Level input form](screenshots/level_strategy.png)
![Level period balances and horizon costs](screenshots/level_report.png)
-->

## Troubleshooting

| Symptom | What to check |
|---|---|
| The Tkinter test window does not open | Use a graphical session and install Tk support for your Python interpreter. On Debian or Ubuntu, the package is typically `python3-tk`. |
| Python cannot import `grey_comparison` or `grey_number_operation` | Download the complete repository and place both project modules beside `main_app.py`. |
| An older project loads with empty fields | Enter α for Chase, or β, the overtime limit, and Level-specific costs for Level. Rerun and save a new copy. |
| A report appears immediately after loading | It may be stored output. Click **Run** to recompute with the current code. |
| Every Chase candidate is rejected | Inspect the reported possibility values and the strict `> α` test. Check whether α is 1. |
| Level selects no plan | Inspect each terminal backlog check. A rejected set is a possible model outcome, not necessarily an application error. |

## Research and teaching applications

Use the application to compare variable and constant workforce policies, explore how uncertainty changes staffing decisions, or demonstrate the difference between a possibility-based feasibility test and a cost-ranking criterion. The period reports also support classroom exercises in which students calculate a candidate by hand and compare it with the software output.

## Versioning and reuse

For reproducible work, identify the exact release tag or commit rather than referring only to the latest branch. Check the repository for a license before redistributing or adapting the code. Public access alone does not grant a general reuse license.

**Keywords:** Grey systems theory, interval grey numbers, aggregate production planning, Chase strategy, Level strategy, workforce planning, minimax regret, operations research, decision support, uncertainty.
