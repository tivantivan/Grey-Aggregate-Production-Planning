"""Constant-workforce grey aggregate planning, using the project's grey APIs."""
import math
import tkinter as tk
from tkinter import messagebox

from grey_aggregate_chase import GreyAPChaseInput, fmt_iv, parse_interval
from grey_number_operation import grey_add, grey_subtract, grey_multiply, grey_divide
from grey_comparison import GreyNumberBatchComparator, MinimaxRegretApproach

ZERO = (0, 0)


def point(x):
    return (x, x)


def grey_sum(values):
    result = ZERO
    for value in values:
        result = grey_add(result, value)
    return result


def above_zero(interval):
    # The document explicitly defines strict comparison for zero balance.
    if tuple(interval) == ZERO:
        return 0.0
    report = GreyNumberBatchComparator([interval, ZERO]).compare_all_pairs()
    for line in report.splitlines():
        if '(X1 > X2)' in line and '=' in line:
            value = float(line.rsplit('=', 1)[1].strip())
            if 0 <= value <= 1:
                return value
    raise ValueError('Cannot read P(X1 > X2) from grey_comparison.')


def level_report(periods, w0, i0, b0, p, costs, *, beta, ot_limit):
    if not 0.5 < beta <= 1:
        raise ValueError('Beta must satisfy 0.5 < beta <= 1.')
    if not 0 <= ot_limit < math.inf:
        raise ValueError('Maximum overtime must be finite and nonnegative.')
    n = len(periods)
    avg = grey_divide(grey_sum(d for _, d in periods), point(n))
    req = grey_divide(avg, p)
    candidates = range(math.ceil(req[0]), math.ceil(req[1]) + 1)
    lines = ['===== Initial data (Level) =====', f'Periods: {n}',
             *(f'  Period {t}: demand={fmt_iv(d)}' for t, d in periods),
             f'Initial workforce W0={w0}; opening inventory I0={i0:g}; opening backlog B0={b0:g}',
             f'Productivity={fmt_iv(p)}; beta={beta}; maximum overtime={ot_limit:g} units/period; no subcontracting',
             'Cost rates: ' + ', '.join(f'C_{key}={fmt_iv(value)}' for key, value in costs.items()),
             '\n===== Step 1: Generate workforce candidates =====',
             f'Average demand = {fmt_iv(avg)}; workforce requirement = {fmt_iv(req)}',
             f'Integer workforce candidates: {candidates.start} through {candidates.stop - 1}',
             'For a mixed balance, retain only the nonnegative part of the classified inventory/backlog.']
    lines.append('\n===== Step 2: Evaluate each candidate period by period =====')
    feasible = []
    for w in candidates:
        hires, fires = max(0, w-w0), max(0, w0-w)
        reg = grey_multiply(point(w), p)
        inv, back = point(i0), point(b0)
        lines.append(f'\nW={w}: initial hires={hires}, layoffs={fires}; regular production={fmt_iv(reg)} each period')
        rows = []
        for period, demand in periods:
            a = grey_subtract(grey_add(grey_subtract(inv, back), reg), demand)
            ot = point(min(ot_limit, max(0, -a[0])))
            net = grey_add(a, ot)
            prob = above_zero(net)
            lines.append(f'  {period}: opening I={fmt_iv(inv)}, B={fmt_iv(back)}, D={fmt_iv(demand)}; '
                         f'A={fmt_iv(a)}, OT={fmt_iv(ot)}, N={fmt_iv(net)}')
            if tuple(net) == ZERO:
                inv, back = ZERO, ZERO
                lines.append('    N=[0,0]: balanced; neither inventory nor backlog.')
            elif prob >= beta:
                lines.append(f'    P(N>0)={prob} >= beta={beta}: inventory')
                inv, back = tuple(max(0, x) for x in net), ZERO
            else:
                lines.append(f'    P(N>0)={prob} < beta={beta}: backlog')
                inv, back = ZERO, tuple(max(0, x) for x in grey_subtract(ZERO, net))
            rows.append((period, ot, inv, back))
            lines.append(f'    Ending I={fmt_iv(inv)}, B={fmt_iv(back)}')
        terminal = above_zero(back)
        passed = terminal < beta
        relation = '<' if passed else '>='
        lines.append(f'  Terminal P(B>0)={terminal} {relation} beta={beta}: ' + ('retain' if passed else 'reject'))
        if not passed:
            continue
        hire = grey_multiply(point(hires), costs['hire'])
        fire = grey_multiply(point(fires), costs['fire'])
        total = grey_add(hire, fire)
        lines.append(f'  One-time costs: hire={fmt_iv(hire)}, fire={fmt_iv(fire)}')
        for period, ot, inv, back in rows:
            amounts = dict(reg=reg, pers=point(w), ot=ot, hold=inv, back=back)
            parts = {k: grey_multiply(costs[k], q) for k, q in amounts.items()}
            subtotal = grey_sum(parts.values())
            total = grey_add(total, subtotal)
            lines.append(f'  {period} costs: ' + ', '.join(f'{k}={fmt_iv(v)}' for k,v in parts.items())
                         + f'; subtotal={fmt_iv(subtotal)}')
        lines.append(f'  Horizon TC({w})={fmt_iv(total)}')
        feasible.append((w, total, hires, fires, reg, rows))
    lines.append('\n===== Step 3: Compare feasible horizon costs =====')
    lines.append('Feasible workforce set: ' + str([v[0] for v in feasible]))
    if not feasible:
        lines.append('No candidate passed the terminal check; no plan selected.')
    else:
        selected = 0
        if len(feasible) > 1:
            # The numerical example ranks ORIGINAL costs largest to smallest.
            order, ranks = MinimaxRegretApproach([v[1] for v in feasible]).rank_numbers()
            lines.append('Regret ranking (largest to smallest grey cost):')
            for idx in order:
                lines.append(f'  W={feasible[idx][0]}: {fmt_iv(feasible[idx][1])}, rank={ranks[idx]}')
            selected = order[-1]
        w, total, h, f, reg, rows = feasible[selected]
        lines.append('\n===== Summary (Level) =====')
        lines.append(f'Selected Level plan: W={w}, initial hires={h}, layoffs={f}; total grey cost={fmt_iv(total)}')
        for period, ot, inv, back in rows:
            lines.append(f'  {period}: regular={fmt_iv(reg)}, OT={fmt_iv(ot)}, I={fmt_iv(inv)}, B={fmt_iv(back)}')
    return '\n'.join(lines)


class GreyAPLevelInput(GreyAPChaseInput):
    strategy_name = 'Level'

    def extra_parameter_inputs(self, params):
        entries = {}
        for col, (key, label) in zip((0, 3), [('beta', 'Beta (0.5 < β ≤ 1):'),
                                               ('ot_limit', 'Max overtime (units/period):')]):
            tk.Label(params, text=label, bg='#2a2a2a', fg='white').grid(row=2, column=col, padx=6, pady=2, sticky='w')
            entry = tk.Entry(params, width=10)
            entry.grid(row=2, column=col+1, padx=4, pady=2)
            entries[key] = entry
        return entries

    def extra_cost_inputs(self, cost):
        result = {}
        for idx, (key, label) in enumerate([('ot', 'Overtime'), ('hold', 'Inventory holding'), ('back', 'Backorder')]):
            row, col = 2 + idx//2, 3*(idx%2)
            tk.Label(cost, text=f'{label} cost [a,b]:', bg='#2a2a2a', fg='white').grid(row=row, column=col, padx=6, pady=2, sticky='w')
            pair = [tk.Entry(cost, width=10) for _ in range(2)]
            for offset, entry in enumerate(pair, 1):
                entry.grid(row=row, column=col+offset, padx=4, pady=2)
            result['C_'+key] = pair
        return result

    def run_planning(self):
        def interval(values, label):
            lo, hi = map(float, values)
            if not (0 <= lo <= hi < math.inf):
                raise ValueError(f'{label}: expected finite bounds 0 <= lower <= upper.')
            return lo, hi

        try:
            periods = []
            for item in self.tree.get_children():
                period, raw = self.tree.item(item, 'values')
                periods.append((period, interval(parse_interval(raw), f'Demand ({period})')))
            if not periods:
                raise ValueError('Enter at least one period.')
            w0 = float(self.w0_entry.get())
            if not w0.is_integer() or w0 < 0:
                raise ValueError('Initial workforce must be a nonnegative integer.')
            i0 = float(self.i0_entry.get().strip() or 0)
            b0 = float(self.b0_entry.get().strip() or 0)
            interval(point(i0), 'Opening inventory')
            interval(point(b0), 'Opening backorder')
            p = interval((self.p_low_entry.get(), self.p_up_entry.get()), 'Productivity')
            if p[0] == 0:
                raise ValueError('Productivity must be strictly positive.')
            fields = {k: (getattr(self, 'c'+k+'_low'), getattr(self, 'c'+k+'_up'))
                      for k in ('reg', 'hire', 'fire', 'pers')}
            fields.update({key[2:]: pair for key, pair in self.extra_costs.items()})
            costs = {k: interval([entry.get() for entry in pair], k) for k, pair in fields.items()}
            try:
                beta = float(self.extra_params['beta'].get())
                ot_limit = float(self.extra_params['ot_limit'].get())
            except ValueError:
                raise ValueError('Enter numeric values for beta and maximum overtime.') from None
            report = level_report(periods, int(w0), i0, b0, p, costs, beta=beta, ot_limit=ot_limit)
        except Exception as exc:
            messagebox.showerror('Level strategy', str(exc))
            return
        self.result_widget.delete('1.0', tk.END)
        self.result_widget.insert(tk.END, report)
