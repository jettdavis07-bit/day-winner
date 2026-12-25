import io,re
f='app/ui.js'; s=io.open(f,encoding='utf-8').read()
a=s.index('const ICONS'); b=s.index('const icon =')
seg=s[a:b]; seg=re.sub(r'(\.\d*?[1-9])0+(?!\d)',r'\1',seg); s=s[:a]+seg+s[b:]
io.open(f,'w',encoding='utf-8',newline='\n').write(s)
print([l for l in seg.split('\n') if 'talk' in l or 'lock' in l])
