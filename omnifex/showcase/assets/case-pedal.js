// Replay the three C5 events from case-pedal.json. Elapsed time starts at the stable press.
(() => {
  const lab = document.getElementById("replay");
  const play = document.getElementById("pedal-play");
  const footswitch = document.getElementById("pedal-switch");
  const state = document.getElementById("pedal-state");
  const events = [[0, "等触点稳定"], [29.64, "开始静音"], [33.87, "继电器切换"], [49.05, "已接入音效"]];
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  let frame = 0;
  function replay() {
    window.cancelAnimationFrame(frame);
    const start = performance.now();
    lab.classList.add("playing");
    play.textContent = "重播";
    function draw(now) {
      const ms = Math.max(0, now - start) / 50;
      let label = events[0][1];
      for (const [time, text] of events) if (ms >= time) label = text;
      if (state.textContent !== label) state.textContent = label;
      if (ms >= 60) {
        lab.classList.remove("playing");
        return;
      }
      lab.style.setProperty("--pos", (reduceMotion.matches ? 100 : ms * 100 / 60) + "%");
      frame = window.requestAnimationFrame(draw);
    }
    draw(start);
  }
  for (const btn of [play, footswitch]) {
    btn.hidden = false;
    btn.addEventListener("click", replay);
  }
})();
