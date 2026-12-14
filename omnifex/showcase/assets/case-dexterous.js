/* Select only submitted poses. C6 also evaluates a grid of 27 combinations. */
(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const write = (id, text) => { byId(id).textContent = text; };
  function switches(id, update) {
    const group = byId(id);
    const buttons = [...group.querySelectorAll("button")];
    for (const button of buttons) button.addEventListener("click", () => {
      for (const item of buttons) item.setAttribute("aria-pressed", item === button);
      update(button);
    });
    group.hidden = false;
  }
  const captions = {
    full: "橙色是小指，绿色是无名指，蓝色是中指。三根手指共用一只舵机。",
    inside: "隐藏掌壳和周围零件，就能看见三根手指后面那根红色杠杆。点红圈看销孔。",
    drive: "红圈标出推杆和杠杆交接的地方。灰色推杆的力由这里的销传给红色杠杆。"
  };
  switches("view-switch", button => {
    const view = button.dataset.view;
    const img = byId("hb-main-img");
    img.src = "assets/img/cases/hb-view-" + view + ".webp";
    img.alt = captions[view];
    const spot = document.querySelector(".hb-spot");
    spot.hidden = view === "full";
    // Project the loaded edge of the central hole through the camera in hb_explorer.py.
    const xy = view === "inside" ? [71.94, 37.93] : [45.76, 51.58];
    spot.style.setProperty("--x", xy[0] + "%");
    spot.style.setProperty("--y", xy[1] + "%");
    write("hb-main-caption", captions[view]);
  });

  const cords = {
    closed: ["三根绳都在", "橙绳拉在红色杠杆下端。蓝绳和绿绳分别从青灰色小轮的上沿、下沿伸出。两根绳会把小轮往相反方向转。", "100%", "以完好时各自的力矩为基准"],
    little: ["橙绳断了，小轮还能稳住", "看红色杠杆的下端，橙绳已经不在了。小轮上还有绿绳和蓝绳。无名指能给出 31.1 N·mm，中指有 29.5 N·mm。", "102.4%", "两指各自和完好时相比，取较小的保留比例"],
    ring: ["绿绳断了，蓝绳和灰绳对拉", "青灰色小轮上只剩中指的蓝绳和灰绳。蓝绳拉弯手指，灰绳把它往回拉。为了让小轮停稳，它们得拉得一样紧，两个方向几乎完全相反。", "179.8°", "沿小轮的轴看，两根绳的拉力夹角"],
    middle: ["蓝绳断了，绿绳和灰绳对拉", "无名指的绿绳从小轮下沿拉，灰绳往回拉。灰绳一放松，小轮就会转。要稳住小轮，两股拉力又几乎抵消了。", "175.7°", "沿小轮的轴看，两根绳的拉力夹角"]
  };
  switches("break-switch", button => {
    const key = button.dataset.cord;
    const [what, why, value, unit] = cords[key];
    const img = byId("break-img");
    img.src = "assets/img/cases/hb-break-" + key + ".webp";
    img.alt = what;
    const opposing = key === "ring" || key === "middle";
    byId("cord-arrows").hidden = !opposing;
    if (opposing) {
      const deviation = key === "ring" ? .24 : 4.27;
      byId("cord-return").setAttribute("transform", "rotate(" + deviation + " 160 27)");
      byId("cord-flex").setAttribute("fill", key === "ring" ? "#477dc4" : "#319674");
    }
    write("break-name", button.textContent);
    write("break-outcome", what);
    write("break-why", why);
    write("break-number", value);
    write("break-unit", unit);
    byId("break-number").classList.toggle("ok", ["closed", "little"].includes(key));
  });

  const explanations = {
    little_stopped: "杠杆转了 32.2°，小指这一端的有效力臂缩到了 3.11 毫米。小指的绳拉得最紧。",
    ring_stopped: "无名指停住，小轮转动，给中指留出行程。小指这端的力臂仍有 8.99 毫米。",
    middle_stopped: "中指停住，无名指继续弯。和挡住无名指时相比，两指互换了位置，最大比值几乎没变。",
    open: "三指一起起步。小指这端的力臂有 8.79 毫米，接近另一端的两倍，三根绳拉得差不多紧。",
    half: "三指都弯到 40°。杠杆只转了 0.17°，三指的净力矩仍然很接近。",
    closed: "三指都弯到 80°。弹簧的反向力矩都升到了约 5.87 N·mm。三指的力矩都变小了，彼此差距也很小。"
  };
  function drawMatrix(data) {
    const grid = document.querySelector(".hb-matrices");
    const angles = [0, 40, 80];
    for (const little of angles) {
      const table = document.createElement("table");
      table.createCaption().textContent = "小指 " + little + "°";
      const cell = (row, type, text, scope) => {
        const el = document.createElement(type);
        el.textContent = text;
        if (scope) el.scope = scope;
        row.appendChild(el);
        return el;
      };
      const head = table.createTHead().insertRow();
      cell(head, "th", "中指 →", "col");
      for (const angle of angles) cell(head, "th", angle + "°", "col");
      const body = table.createTBody();
      for (const ring of angles) {
        const row = body.insertRow();
        cell(row, "th", ring + "°", "row");
        for (const middle of angles) {
          const pose = data.poses.find(p => p.deg[0] === little && p.deg[1] === ring && p.deg[2] === middle);
          const fail = pose.ratio > data.limit;
          const value = cell(row, "td", (fail ? "× " : "") + pose.ratio.toFixed(2));
          if (fail) value.className = "bad";
        }
      }
      grid.appendChild(table);
    }
    byId("grip-matrix").hidden = false;
  }
  fetch("assets/hb-grip.json").then(res => res.json()).then(data => {
    const bars = document.querySelectorAll(".hb-bars div");
    switches("grip-switch", button => {
      const pose = data.poses.find(p => p.id === button.dataset.pose);
      const img = byId("grip-img");
      img.src = pose.image;
      img.alt = button.textContent + "，小指、无名指和中指依次弯曲 " + pose.deg.join("°、") + "°";
      bars.forEach((bar, i) => {
        bar.querySelector("em").textContent = pose.deg[i] + "°";
        bar.querySelector("b").textContent = pose.net[i].toFixed(2);
        bar.querySelector("i").style.setProperty("--length", (pose.net[i] / 60 * 100) + "%");
      });
      const pass = pose.ratio <= data.limit;
      write("grip-ratio", pose.ratio.toFixed(2) + " 倍");
      write("grip-status", pass ? "在 1.30 倍以内" : "超过 1.30 倍");
      byId("grip-status").parentElement.classList.toggle("ok", pass);
      write("grip-caption", explanations[pose.id]);
    });
    drawMatrix(data);
  }).catch(() => {
    // Static HTML retains the worst case, the calculation and the data link.
    byId("grip-switch").hidden = true;
  });
})();
