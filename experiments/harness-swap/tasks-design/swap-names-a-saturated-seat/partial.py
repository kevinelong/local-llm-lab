import io

p = 'tools/harness_swap.py'
s = io.open(p, encoding='utf-8').read()
anchor = '    p = sign_test(b, c)'
assert anchor in s, 'verdict anchor missing'
# the plausible half-fix: a ceiling flag only for the degenerate n == 0 case, not for a real sweep where both pass
s = s.replace(anchor,
              '    ceiling = (n == 0)\n' + anchor, 1)
old_ret = '    return {"n": n, "a_wins": b, "b_wins": c, "p_sign": p,'
assert old_ret in s
s = s.replace(old_ret,
              '    return {"n": n, "a_wins": b, "b_wins": c, "p_sign": p, "ceiling": ceiling,', 1)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('partial: a ceiling flag only for the empty seat')
