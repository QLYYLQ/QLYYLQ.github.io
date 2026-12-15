// The C5 recording supplies the switch times only. Sound is a separate browser demo.
(() => {
  "use strict";
  const lab = document.querySelector("#replay .pedal-lab");
  const play = document.getElementById("pedal-play");
  const footswitch = document.getElementById("pedal-switch");
  const state = document.getElementById("pedal-state");
  const slider = document.getElementById("pedal-time");
  const readout = document.getElementById("playhead");
  const reset = document.getElementById("pedal-reset");
  const targets = lab.querySelectorAll("[data-event]");
  const dials = lab.querySelectorAll("[data-knob]");
  const info = document.getElementById("dial-info");
  const listen = document.getElementById("pedal-audio");
  const monitor = document.getElementById("fx-monitor");
  const events = [[0, "原声"], [29.64, "开始静音"], [33.87, "继电器已切换，仍静音"], [49.05, "已接入音效"]];
  const preset = Object.fromEntries(Array.from(dials, el => [el.dataset.knob, Number(el.getAttribute("aria-valuenow"))]));
  const knobs = { ...preset };
  let ms = 0;
  let phase = -1;
  let frame = 0;
  let pressTimer;
  let synth = null;

  // Build an original picked-string loop. No task audio or microphone is used.
  function phrase(context) {
    const rate = context.sampleRate;
    const beat = .32;
    const chords = [[40, 47, 52, 55, 59, 64], [36, 43, 48, 55, 60, 64],
      [43, 47, 50, 55, 59, 67], [38, 45, 50, 57, 59, 66]];
    const bar = beat * 8;
    const buffer = context.createBuffer(1, Math.round(4 * bar * rate), rate);
    const samples = buffer.getChannelData(0);
    function pluck(note, time, strength) {
      const period = rate / (440 * Math.pow(2, (note - 69) / 12));
      const length = Math.round(period - .5);
      const string = new Float32Array(length);
      for (let i = 0; i < length; i++) string[i] = Math.random() * 2 - 1;
      const dc = string.reduce((sum, v) => sum + v, 0) / length;
      for (let i = 0; i < length; i++) {
        string[i] = (string[i] - dc) * .39 + Math.sin(2 * Math.PI * i / length) * .61;
      }
      const duration = Math.floor(1.6 * rate);
      const start = Math.floor(time * rate);
      let last = 0;
      for (let i = 0; i < duration; i++) {
        const pos = i % length;
        const value = string[pos];
        const env = Math.min(1, i / (rate * .002), (duration - i) / (rate * .08));
        samples[(start + i) % samples.length] += strength * env * value;
        string[pos] = .497 * (last + value);
        last = value;
      }
    }
    chords.forEach((chord, i) => {
      [0, 2, 4, 3, 1, 4, 5, 3].forEach((n, j) => pluck(chord[n], i * bar + j * beat, j % 4 ? .27 : .39));
      pluck(chord[1], i * bar + .013, .17);
      pluck(chord[3], i * bar + .027, .14);
    });
    return buffer;
  }

  function createPreview(context) {
    const source = context.createBufferSource();
    const dry = context.createGain();
    const wet = context.createGain();
    const drive = context.createGain();
    const clip = context.createWaveShaper();
    const tone = context.createBiquadFilter();
    const low = context.createBiquadFilter();
    const high = context.createBiquadFilter();
    const level = context.createGain();
    const output = context.createGain();
    source.buffer = phrase(context);
    source.loop = true;
    clip.curve = Float32Array.from({ length: 4097 }, (_, i) => Math.tanh((i - 2048) / 720));
    clip.oversample = "2x";
    tone.type = "lowpass";
    tone.Q.value = -.5;
    low.type = "lowshelf";
    low.frequency.value = 260;
    high.type = "highshelf";
    high.frequency.value = 2300;
    output.gain.value = dry.gain.value = wet.gain.value = 0;
    source.connect(dry).connect(level);
    source.connect(drive).connect(clip).connect(tone).connect(low).connect(high).connect(wet).connect(level);
    level.connect(output).connect(context.destination);
    source.start();
    output.gain.setTargetAtTime(.16, context.currentTime, .012);
    const smooth = (param, value) => param.setTargetAtTime(value, context.currentTime, .009);
    return {
      update() {
        const mix = knobs.mix / 100;
        // Match only the order of states in Neon's slowed replay.
        smooth(dry.gain, phase === 0 ? 1 : phase === 3 ? 1 - mix : 0);
        smooth(wet.gain, phase === 3 ? mix * .44 : 0);
        smooth(drive.gain, .32 * Math.pow(35, knobs.drive / 100));
        smooth(tone.frequency, 360 * Math.pow(27, knobs.tone / 100));
        smooth(low.gain, (knobs.bass - 50) * .15);
        smooth(high.gain, (knobs.treble - 50) * .15);
        smooth(level.gain, knobs.level / 100);
      },
      stop() {
        smooth(output.gain, 0);
        source.stop(context.currentTime + .06);
        source.onended = () => context.close();
      }
    };
  }

  function showSource() {
    monitor.hidden = !synth;
    if (!synth) return;
    if (phase === 0) monitor.textContent = "原声 · 踩下后接入音效";
    else if (phase === 3) monitor.textContent = "音效 · 再踩一次重播";
    else monitor.textContent = frame ? "切换中 · 暂时静音" : "静音 · 继续回放可试听";
  }

  function stopAudio() {
    if (synth) synth.stop();
    synth = null;
    showSource();
    listen.setAttribute("aria-pressed", "false");
    listen.querySelector("span").textContent = "试听合成琴声";
  }
  listen.addEventListener("click", async () => {
    if (synth) {
      stopAudio();
      return;
    }
    let context;
    try {
      const Audio = window.AudioContext || window.webkitAudioContext;
      context = new Audio();
      const running = context.resume();
      synth = createPreview(context);
      synth.update();
      showSource();
      listen.setAttribute("aria-pressed", "true");
      listen.querySelector("span").textContent = "停止试听";
      await running;
    } catch {
      if (context && context.state !== "closed") context.close();
      synth = null;
      showSource();
      listen.hidden = true;
      document.getElementById("audio-unavailable").hidden = false;
    }
  });

  // Vertical or horizontal drags work even after the pointer leaves the dial.
  function turn(dial, value) {
    const v = Math.round(Math.max(0, Math.min(100, value)));
    knobs[dial.dataset.knob] = v;
    dial.style.setProperty("--value", v);
    dial.setAttribute("aria-valuenow", v);
    dial.setAttribute("aria-valuetext", v + "%");
    info.textContent = dial.getAttribute("aria-label") + "　" + v + "%";
    if (synth) synth.update();
  }

  for (const dial of dials) {
    const key = dial.dataset.knob;
    let drag = null;
    dial.removeAttribute("aria-disabled");
    dial.tabIndex = 0;
    dial.addEventListener("focus", () => turn(dial, knobs[key]));
    dial.addEventListener("pointerdown", e => {
      if (e.button !== 0 || drag) return;
      e.preventDefault();
      dial.focus({ preventScroll: true });
      drag = { id: e.pointerId, x: e.clientX, y: e.clientY, value: knobs[key], moved: false };
      dial.setPointerCapture(e.pointerId);
      dial.classList.add("dragging");
    });
    dial.addEventListener("pointermove", e => {
      if (!drag || e.pointerId !== drag.id) return;
      const distance = e.clientX - drag.x + drag.y - e.clientY;
      if (Math.abs(distance) > 2) drag.moved = true;
      if (drag.moved) turn(dial, drag.value + distance * .65);
    });
    dial.addEventListener("pointerup", e => {
      if (!drag || drag.id !== e.pointerId || drag.moved) return;
      const rect = dial.querySelector(".fx-dial").getBoundingClientRect();
      const x = e.clientX - rect.left - rect.width / 2;
      const y = rect.top + rect.height / 2 - e.clientY;
      const radius = Math.hypot(x, y) / rect.width;
      if (radius > .18 && radius < .68) turn(dial, (Math.atan2(x, y) * 180 / Math.PI + 135) / 2.7);
    });
    dial.addEventListener("lostpointercapture", () => {
      drag = null;
      dial.classList.remove("dragging");
    });
    dial.addEventListener("keydown", e => {
      const v = knobs[key], step = e.shiftKey ? 5 : 1;
      const moves = { ArrowUp: v + step, ArrowRight: v + step, ArrowDown: v - step, ArrowLeft: v - step,
        PageUp: v + 10, PageDown: v - 10, Home: 0, End: 100, Escape: preset[key] };
      if (!Object.hasOwn(moves, e.key)) return;
      e.preventDefault();
      turn(dial, moves[e.key]);
    });
  }

  function updatePlayButton() {
    play.lastElementChild.textContent = frame ? "暂停" : ms === 60 ? "重播" : ms ? "继续" : "播放";
    lab.classList.toggle("playing", !!frame);
    showSource();
  }
  function render(value) {
    ms = Math.min(60, Math.max(0, Math.round(value * 100) / 100));
    lab.style.setProperty("--pos", (ms * 100 / 60) + "%");
    readout.value = ms.toFixed(2) + " ms";
    slider.value = ms;
    const next = events.filter(([time]) => ms >= time).length - 1;
    if (next !== phase) {
      phase = next;
      lab.dataset.phase = phase;
      state.textContent = events[phase][1];
      showSource();
      targets.forEach(btn => btn.setAttribute("aria-pressed", String(+btn.dataset.event === phase)));
      if (synth) synth.update();
    }
    slider.setAttribute("aria-valuetext", ms.toFixed(2) + " 毫秒，Neon " + events[phase][1]);
  }
  function seek(time) {
    cancelAnimationFrame(frame);
    frame = 0;
    render(time);
    updatePlayButton();
  }
  function replay(from) {
    seek(from);
    if (from === 0) {
      clearTimeout(pressTimer);
      footswitch.classList.add("pressed");
      pressTimer = setTimeout(() => footswitch.classList.remove("pressed"), 155);
    }
    const start = performance.now();
    function draw(now) {
      render(from + Math.max(0, now - start) / 50);
      if (ms === 60) {
        frame = 0;
        updatePlayButton();
      } else frame = requestAnimationFrame(draw);
    }
    frame = requestAnimationFrame(draw);
    updatePlayButton();
  }
  play.addEventListener("click", () => frame ? seek(ms) : replay(ms === 60 ? 0 : ms));
  footswitch.addEventListener("click", () => replay(0));
  slider.addEventListener("input", () => seek(slider.valueAsNumber));
  targets.forEach(btn => {
    btn.disabled = false;
    btn.addEventListener("click", () => seek(events[Number(btn.dataset.event)][0]));
  });
  reset.addEventListener("click", () => {
    stopAudio();
    clearTimeout(pressTimer);
    footswitch.classList.remove("pressed");
    dials.forEach(dial => turn(dial, preset[dial.dataset.knob]));
    info.textContent = "上下拖动旋钮调音色";
    seek(0);
  });
  function suspend() {
    if (frame) seek(ms);
    stopAudio();
  }
  document.addEventListener("visibilitychange", () => { if (document.hidden) suspend(); });
  window.addEventListener("pagehide", suspend);
  footswitch.disabled = false;
  document.querySelector("[data-instruction]").hidden = false;
  lab.querySelector(".fx-console").hidden = false;
  listen.hidden = slider.hidden = play.parentElement.hidden = false;
  lab.dataset.ready = "true";
  seek(0);
})();
