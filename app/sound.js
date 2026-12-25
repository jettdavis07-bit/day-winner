/* Sounds, all made here from scratch: soft bells for the moments that matter, and a quiet bed of sound to work under.
   Nothing plays until the person has pressed something, and never when sound is switched off. */
(function () {
  'use strict';
  let ctx = null, out = null, bed = null, on = true;
  const HUMS = [['', 'Quiet'], ['lake', 'Lake'], ['rain', 'Rain'], ['brown', 'Brown noise']];

  function wake() {
    try {
      if (!ctx) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return false; ctx = new A(); out = ctx.createGain(); out.gain.value = 0.9; out.connect(ctx.destination); }
      if (ctx.state === 'suspended') ctx.resume().catch(() => {});
      return true;
    } catch (e) { return false; }
  }
  /** One soft bell: a few sine partials that fade at different speeds. */
  function bell(freq, at, gain, long) {
    const t = ctx.currentTime + at;
    [[1, 1, 1], [2.01, 0.34, 0.6], [2.99, 0.14, 0.38], [4.2, 0.05, 0.22]].forEach(([m, g, d]) => {
      const o = ctx.createOscillator(), a = ctx.createGain(); o.type = 'sine'; o.frequency.value = freq * m;
      a.gain.setValueAtTime(0.0001, t); a.gain.exponentialRampToValueAtTime(gain * g, t + 0.012); a.gain.exponentialRampToValueAtTime(0.0001, t + long * d);
      o.connect(a); a.connect(out); o.start(t); o.stop(t + long * d + 0.05);
    });
  }
  /** A slow swell of warm tone under the bells. */
  function pad(freqs, at, gain, rise, fall) {
    const t = ctx.currentTime + at, f = ctx.createBiquadFilter(), a = ctx.createGain(); f.type = 'lowpass'; f.frequency.setValueAtTime(320, t); f.frequency.linearRampToValueAtTime(1500, t + rise); f.frequency.linearRampToValueAtTime(300, t + rise + fall);
    a.gain.setValueAtTime(0.0001, t); a.gain.linearRampToValueAtTime(gain, t + rise); a.gain.linearRampToValueAtTime(0.0001, t + rise + fall); f.connect(a); a.connect(out);
    freqs.forEach((q, i) => { [-4, 4].forEach(c => { const o = ctx.createOscillator(); o.type = 'triangle'; o.frequency.value = q; o.detune.value = c + i; o.connect(f); o.start(t); o.stop(t + rise + fall + 0.1); }); });
  }
  const play = f => (...a) => { if (on && wake()) { try { f(...a); } catch (e) { /* a missed chime is fine */ } } };

  const Sound = {
    HUMS,
    set(v) { on = !!v; if (!on) Sound.hum(''); },
    wake,
    start: play(() => { bell(392, 0, 0.13, 1.8); bell(587.33, 0.16, 0.12, 2.4); }),
    done: play(() => { bell(659.25, 0, 0.11, 1.4); bell(880, 0.10, 0.09, 1.8); }),
    time: play(() => { bell(523.25, 0, 0.17, 3); bell(659.25, 0.55, 0.15, 3); bell(783.99, 1.1, 0.14, 4); }),
    win: play(() => { pad([130.81, 196, 261.63, 329.63], 0, 0.055, 2.4, 3.6);[523.25, 659.25, 783.99, 1046.5, 1318.5].forEach((f, i) => bell(f, 0.5 + i * 0.26, 0.12, 3.6)); }),
    night: play(() => { pad([110, 164.81, 220], 0, 0.05, 2.2, 5); bell(659.25, 0.4, 0.09, 4); bell(493.88, 1.3, 0.09, 4); bell(329.63, 2.4, 0.10, 6); }),
    /** Something quiet to work under. '' stops it. */
    hum(kind) {
      if (bed) { const b = bed; bed = null; try { b.gain.gain.cancelScheduledValues(ctx.currentTime); b.gain.gain.setTargetAtTime(0, ctx.currentTime, 0.5); setTimeout(() => { b.stop.forEach(n => { try { n.stop(); } catch (e) { /* already stopped */ } }); clearInterval(b.tick); b.gain.disconnect(); }, 2500); } catch (e) { /* gone */ } }
      if (!kind || !on || !wake()) return;
      try {
        const n = ctx.sampleRate * 6, buf = ctx.createBuffer(2, n, ctx.sampleRate);
        for (let c = 0; c < 2; c++) {
          const d = buf.getChannelData(c); let b = 0, p = [0, 0, 0];
          for (let i = 0; i < n; i++) { const w = Math.random() * 2 - 1; if (kind === 'brown') { b = (b + 0.02 * w) / 1.02; d[i] = b * 3.2; } else { p[0] = 0.997 * p[0] + w * 0.029; p[1] = 0.985 * p[1] + w * 0.032; p[2] = 0.95 * p[2] + w * 0.048; d[i] = (p[0] + p[1] + p[2] + w * 0.03) * 0.9; } }
          for (let i = 0; i < 4000; i++) { const k = i / 4000; d[i] = d[i] * k + d[n - 4000 + i] * (1 - k); }      // so the loop has no seam
        }
        const src = ctx.createBufferSource(), gain = ctx.createGain(), f = ctx.createBiquadFilter(), stop = [src]; src.buffer = buf; src.loop = true; src.loopEnd = (n - 4000) / ctx.sampleRate;
        gain.gain.value = 0; gain.gain.setTargetAtTime(kind === 'brown' ? 0.20 : kind === 'rain' ? 0.17 : 0.15, ctx.currentTime, 1.2); let tick = 0;
        if (kind === 'lake') {                                       // slow water: the filter breathes in and out
          f.type = 'lowpass'; f.frequency.value = 520; const lfo = ctx.createOscillator(), depth = ctx.createGain(), sway = ctx.createGain(), l2 = ctx.createOscillator(), d2 = ctx.createGain();
          lfo.frequency.value = 0.11; depth.gain.value = 260; lfo.connect(depth); depth.connect(f.frequency); sway.gain.value = 0.75; l2.frequency.value = 0.07; d2.gain.value = 0.25; l2.connect(d2); d2.connect(sway.gain); lfo.start(); l2.start(); stop.push(lfo, l2);
          src.connect(f); f.connect(sway); sway.connect(gain);
        } else if (kind === 'rain') { f.type = 'highpass'; f.frequency.value = 700; const g = ctx.createBiquadFilter(); g.type = 'lowpass'; g.frequency.value = 7000; src.connect(f); f.connect(g); g.connect(gain); } else { f.type = 'lowpass'; f.frequency.value = 900; src.connect(f); f.connect(gain); }
        gain.connect(out); src.start(); bed = { gain, stop, tick, kind };
      } catch (e) { bed = null; }
    },
    get humming() { return bed ? bed.kind : ''; },
  };
  window.Sound = Sound;
})();
