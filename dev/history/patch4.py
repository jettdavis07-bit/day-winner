import io
f='app/scene.js'; s=io.open(f,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1, (s.count(a),a[:90])
    s=s.replace(a,b)
rep("MOON,MOONX,FADE","MOON,MOONX,MOONY,FADE")
rep("vec2 m=(p-vec2(MOONX,.80))/.036;","vec2 m=(p-vec2(MOONX,MOONY))/.036;")
rep("put(pr, 'MOONX', (s.moonAt - 0.5) * asp);","put(pr, 'MOONX', (s.moonAt - 0.5) * asp); put(pr, 'MOONY', s.moonY);")
rep("s.horizon + pal.sunY * (1 - s.horizon)]);","s.horizon + pal.sunY * (1 - s.horizon) * s.lift]);")
rep("fade: 0.10, calm: 1, bow: 0, own: [] };","fade: 0.10, calm: 1, bow: 0, own: [], lift: 1, moonY: 0.80, crop: null };")
rep("""      const pr = mainFor(place), asp = w / h, day = clamp(pal.light * 1.4, 0, 1);
      gl.bindFramebuffer(gl.FRAMEBUFFER, target); gl.viewport(0, 0, w, h); gl.useProgram(pr.p);""",
"""      const pr = mainFor(place), asp = w / h, day = clamp(pal.light * 1.4, 0, 1), crop = !target && s.crop;
      gl.bindFramebuffer(gl.FRAMEBUFFER, target); gl.viewport(0, 0, w, h); gl.useProgram(pr.p);
      if (crop) { gl.enable(gl.SCISSOR_TEST); gl.scissor(0, Math.floor(crop[0] * h), w, Math.ceil((crop[1] - crop[0]) * h)); }   // only the part that shows""")
rep("""        points(list, Math.max(5, h * 0.0135), 1, 0, 0.30);
      }
    }""","""        points(list, Math.max(5, h * 0.0135), 1, 0, 0.30);
      }
      if (crop) gl.disable(gl.SCISSOR_TEST);
    }""")
rep("const sx = w * (s.sunAt + pal.sunX), sy = hz - pal.sunY * hz,","const sx = w * (s.sunAt + pal.sunX), sy = hz - pal.sunY * hz * s.lift,")
# place thresholds
for a,b in (("need: 7, ground: 'sand'","need: 7, ground: 'sand'"),("name: 'High Pines', need: 12","name: 'High Pines', need: 14"),("name: 'City Water', need: 20","name: 'City Water', need: 25"),("name: 'Above the Clouds', need: 30","name: 'Above the Clouds', need: 40")):
    rep(a,b)
io.open(f,'w',encoding='utf-8',newline='\n').write(s)
