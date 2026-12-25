import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for a,b in pairs:
        assert s.count(a)>=1,(f,a[:80]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/app.js',[("t.big ? ' one' : ''","t.big ? ' lead1' : ''"),('`<li class="${d.type}"${d.k === C.today()','`<li class="is-${d.type}"${d.k === C.today()')])
sub('app/app.css',[(".one .tt b {",".lead1 .tt b {"),(".week .now .spot",".week .is-now .spot"),(".week .before .spot, .week .next .spot, .week .quiet .spot",".week .is-before .spot, .week .is-next .spot, .week .is-quiet .spot")])
sub('dev/mock.js',[("  if (P('sync')) window.DAY_SCENE_SYNC = true;","  if (P('sync')) { window.DAY_SCENE_SYNC = true; if (!P('moving')) document.write('<style>*,*::before,*::after{animation-duration:.01ms!important;animation-delay:0s!important;transition-duration:.01ms!important;transition-delay:0s!important}</style>'); }")])
print('ok')
