"""python dev/x_ax.py 390x844 "query" [js ...]   Prints the page as a screen reader gets it: role, name, state, in reading order. '@sel' clicks, a number waits."""
import sys, json; sys.path.insert(0, 'dev'); from cdp import Browser
w, h = map(int, sys.argv[1].split('x'))
SKIP = {'generic', 'none', 'InlineTextBox', 'LineBreak', 'presentation'}
def tree(p):
    p.do('Accessibility.enable'); N = p.do('Accessibility.getFullAXTree')['nodes']; by = {n['nodeId']: n for n in N}; out = []
    def val(n, k): return (n.get(k) or {}).get('value', '')
    def walk(n, d):
        if n.get('ignored'):
            for c in n.get('childIds', []): walk(by[c], d)
            return
        role = val(n, 'role'); name = str(val(n, 'name')).replace('\n', ' ')[:90]; props = {q['name']: q['value'].get('value') for q in n.get('properties', [])}
        show = role not in SKIP and not (role == 'StaticText' and by.get(n.get('parentId'), {}) and val(by[n['parentId']], 'name') == val(n, 'name'))
        if show:
            st = ' '.join(f'{k}={v}' for k, v in props.items() if k in ('pressed', 'expanded', 'checked', 'disabled', 'level', 'live', 'modal', 'invalid', 'busy', 'hidden', 'haspopup') and v not in (None, False, 'false') or k in ('pressed', 'expanded', 'checked') )
            desc = str(val(n, 'description'))[:60]; out.append('  ' * d + f'{role}: "{name}"' + (f' [{st}]' if st else '') + (f' ({desc})' if desc else '') + (f' ={str(val(n, "value"))[:30]}' if val(n, 'value') != '' else ''))
        for c in n.get('childIds', []): walk(by[c], d + (1 if show else 0))
    walk(N[0], 0); return out
with Browser() as b:
    p = b.page(w, h, mobile=w < 700); p.open(sys.argv[2], settle=.9)
    for js in sys.argv[3:]:
        if js.startswith('@'): p.click(js[1:]); p.wait(.7)
        elif js.replace('.', '', 1).isdigit(): p.wait(float(js))
        elif js == 'TREE': print('\n'.join(tree(p))); print('-' * 60)
        else: r = p.js(js); print('>', json.dumps(r, ensure_ascii=False)[:600]) if r is not None else None
    if 'TREE' not in sys.argv: print('\n'.join(tree(p)))
