"""python dev/x_mont.py out scale name name ...   Puts pictures already in dev/shots side by side."""
import sys; sys.path.insert(0, 'dev'); from cdp import Browser
with Browser() as b: print(b.montage(sys.argv[1], sys.argv[3:], float(sys.argv[2])))
