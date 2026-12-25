import io
f='app/scene.js'; s=io.open(f,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:100]); s=s.replace(a,b)
rep("let anim = null, pulseTo = 0, homeTo = null, cost = 0, wait = null;","let anim = null, pulseTo = 0, homeTo = null, cost = 0, wait = null, pace = 1, paceTo = 1, soft = null;")
rep("last = now; if (!st.still) clock += dt;","last = now; pace += (paceTo - pace) * Math.min(1, dt * (paceTo ? 3 : 0.8)); if (!st.still) clock += dt * pace;\n      if (soft != null && !anim) { st.T += (soft - st.T) * Math.min(1, dt * 1.2); if (Math.abs(soft - st.T) < 0.0004) { st.T = soft; soft = null; } }")
rep("if (b || (gl && !st.still)) { draw(); if (gap < 400) cost = cost * 0.94 + gap * 0.06; }","if (b || (gl && !st.still && (pace > 0.03 || soft != null))) { draw(); if (gap < 400) cost = cost * 0.94 + gap * 0.06; }")
rep("if (k === 'T') { if (anim) { const a = anim; anim = null; a.done(); } st.T = clamp(next.T, 0, 2); }","if (k === 'T') { if (anim) { const a = anim; anim = null; a.done(); } soft = null; st.T = clamp(next.T, 0, 2); }")
rep("if (!running || st.still || !gl) draw();\n        return api;","if (!running || st.still || !gl || pace <= 0.03) draw();\n        return api;")
rep("        T = clamp(T, 0, 2);\n        if (anim) { const a = anim; anim = null; a.done(); }\n        if (st.still","        T = clamp(T, 0, 2); soft = null;\n        if (anim) { const a = anim; anim = null; a.done(); }\n        if (st.still")
rep("      pulse(v) { pulseTo = st.still ? 0 : clamp(v, 0, 1); },","""      pulse(v) { pulseTo = st.still ? 0 : clamp(v, 0, 1); },
      /** Ease quietly toward a time of day, for light that creeps up while someone works. */
      toward(T) { T = clamp(T, 0, 2); if (anim) return; if (st.still || !running || pace <= 0.03) { if (Math.abs(st.T - T) > 0.0008) { st.T = T; draw(); } } else soft = T; },
      /** Let the water and clouds come to rest, or wake them again. */
      rest(v) { paceTo = v ? 0 : 1; if (!v && pace <= 0.03) pace = 0.05; },""")
io.open(f,'w',encoding='utf-8',newline='\n').write(s); print('ok')
f='app/coach.js'; s=io.open(f,encoding='utf-8').read()
rep("kill(ing)? my ?self|kms|","kill(ing)? my ?self|(?<!\\d)(?<!\\d )kms|")
rep("(want|wanna|going|wish i could) (to )?die","(want|wanna|wish i could) (to )?die")
io.open(f,'w',encoding='utf-8',newline='\n').write(s); print('ok2')
