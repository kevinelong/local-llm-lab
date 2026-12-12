import io

p = 'tools/harness_swap.py'
s = io.open(p, encoding='utf-8').read()
old = '''    return {"n": n, "a_wins": b, "b_wins": c, "p_sign": p,
            "verdict": ("RESOLVED" if p < 0.05 and (b or c) else "NOT RESOLVED"),
            "mean_seconds": {k: (sum(v) / len(v) if v else None) for k, v in times.items()},
            "tasks": n}'''
assert old in s, 'verdict return block missing'
new = '''    ceiling = (n > 0 and b == 0 and c == 0)
    out = {"n": n, "a_wins": b, "b_wins": c, "p_sign": p,
           "verdict": ("RESOLVED" if p < 0.05 and (b or c) else "NOT RESOLVED"),
           "mean_seconds": {k: (sum(v) / len(v) if v else None) for k, v in times.items()},
           "tasks": n}
    if ceiling:
        out["ceiling"] = True
        out["why"] = ("ceiling: every pair passed on both arms, so this seat cannot rank them - "
                      "the task set is too easy for these harnesses, not a tie")
    return out'''
s = s.replace(old, new, 1)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('fix: a saturated seat is named')
