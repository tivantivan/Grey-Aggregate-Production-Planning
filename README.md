# Grey Aggregate Production Planning

This repository contains the Python code accompanying a research paper currently under peer review. The application compares two aggregate production planning strategies when demand, worker productivity, and costs are represented by interval grey numbers.

The **Chase strategy** adjusts the workforce each period to meet demand. The **Level strategy** keeps the workforce constant throughout the planning horizon and accounts for overtime, inventory, and backorders. Both strategies produce step-by-step reports showing the workforce alternatives considered, the selection process, and the resulting cost intervals.

## What to download

1. Install **Python 3 with Tkinter** on your computer. Tkinter provides the graphical interface.
2. On the repository page, select **Code → Download ZIP** and extract the archive.
3. Keep the five Python files listed below in the same directory. Keep the four JSON example files available if you want to run the supplied cases. You do not need them to enter your own data.

## What each Python file does

| File | Purpose |
| --- | --- |
| `main_app.py` | Opens the main application window and provides access to the planning strategies and grey number tools. |
| `grey_number_operation.py` | Performs arithmetic on interval grey numbers, including addition, subtraction, multiplication, and division. |
| `grey_comparison.py` | Compares grey numbers using degrees of possibility and ranks alternatives using minimax regret. |
| `grey_aggregate_chase.py` | Provides the shared planning input form and implements period-by-period workforce selection and cost calculations for Chase. |
| `grey_aggregate_level.py` | Evaluates constant workforce alternatives and calculates overtime, inventory, backorders, and total costs for Level. |

## How to start the application

1. Open a terminal or Command Prompt in the extracted folder containing `main_app.py`.
2. Check whether Tkinter is available:

   ```bash
   python -m tkinter
   ```

   If a test window opens, close it and continue. If it does not, install Tkinter for your Python installation before proceeding.

3. **Run only `main_app.py`** to open the main window. It loads the other four modules automatically.

   ```bash
   python main_app.py
   ```

   If your system uses `py` on Windows or `python3` on macOS or Linux, use that command instead of `python` in both steps.

4. In the left panel, expand **Grey POM → Grey aggregate planning** and select **Chase strategy** or **Level strategy**.

## Four example projects

The four JSON files cover two cases. Each case has a separate project file for each strategy so you can compare the two approaches on the same planning problem.

### Numerical example from the paper

- **Chase:** Use this file to follow the paper’s numerical example period by period and examine workforce changes, hiring, layoffs, and costs.
- **Level:** Use this file to examine how different constant workforce levels affect overtime, inventory, backorders, and total cost in the same numerical example.

### Industrial case study

- **Chase:** Use this file to explore how workforce requirements change in response to demand in the industrial case.
- **Level:** Use this file to evaluate how a constant workforce handles the same industrial demand through regular production, overtime, inventory, and backorders.

## How to run an example

1. Select the strategy that matches the example file.
2. Click **Load Project** and open the corresponding `.json` file.
3. Review the loaded inputs. For Chase, check the capacity threshold **α**. For Level, check the balance threshold **β** and the overtime limit.
4. Click **Run (Chase)** or **Run (Level)** to calculate the plan and display the step-by-step report.
5. To compare strategies, switch to the other strategy and load its file for the same case. Compare the workforce decisions and total cost intervals in the two reports.

To experiment with different inputs, rerun the calculation and use **Save Project** to save a new copy without overwriting the original example.
