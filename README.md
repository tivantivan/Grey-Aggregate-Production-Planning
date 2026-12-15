# Grey Aggregate Production Planning

A Python desktop application for comparing production plans when demand, worker productivity, and costs are known only within intervals.

- **Chase strategy:** Adjusts the workforce each period and tests production capacity against a user-defined threshold (α).
- **Level strategy:** Keeps the workforce constant across periods and tracks overtime, inventory, and backorders using a user-defined balance threshold (β).
- **Workforce selection:** Evaluates every integer workforce size within the calculated bounds and uses minimax regret to rank feasible alternatives by cost.
- **Step-by-step reports:** Shows candidate evaluations, workforce changes, and cost intervals. Save inputs and reports as JSON projects to revisit or compare runs.

## Getting started

Use Python 3 with Tkinter. Keep all project modules in the same directory and run:

```bash
python main_app.py
```

Choose **Chase** or **Level**, enter the planning data or load a JSON project, and click **Run** to calculate a new plan.
