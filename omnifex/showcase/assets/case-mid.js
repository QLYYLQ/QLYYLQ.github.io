/* Each state points to a separately rendered model. Only two inputs were scored
   in the window experiment, so there is no interpolated score between them. */
(() => {
  "use strict";
  const get = id => document.getElementById(id);
  const write = (id, value) => { get(id).textContent = value; };
  const names = {sonnet:"Sonnet 5.5",neon:"Neon",reference:"参考解",v1:"起点 V1",shifted:"左移 1.90 毫米的实验副本"};
  const front = {
    sonnet:"Sonnet 5.5 的前壳挡住了「2」的左下角。",
    neon:"Neon 的数字完整可见。左边框与显示区之间还有 0.325 毫米。",
    reference:"参考解在显示区左右各留了 0.40 毫米。"
  };
  const models = {
    v1:["起点的前壳只开了一个小方窗。右上方的后壳原本装一块软包电池。","原板长 45 毫米，屏幕排线插座靠近左端。"],
    neon:["Neon 的前壳和后壳。右上方的电池仓里，电芯沿径向最多可动 0.293 毫米。","主板长 72.3 毫米。左边一排细长的焊盘用来焊接屏幕排线插座。"],
    sonnet:["Sonnet 的后壳把电池固定得最紧。电芯沿径向最多可动 0.234 毫米。","主板长 66.2 毫米，比 Neon 短 6.1 毫米。排线从左边的缺口绕到元件面。"],
    reference:["参考解的前壳窗口左右对称。后壳里的电芯沿径向最多可动 0.84 毫米。","参考解的主板长 74.5 毫米，排线中心与插座中心只偏了 0.025 毫米。"]
  };
  function switches(id, action) {
    const bar = get(id);
    const buttons = [...bar.querySelectorAll("button")];
    for (const button of buttons) {
      button.addEventListener("click", () => {
        for (const item of buttons) item.setAttribute("aria-pressed", item === button);
        action(button.dataset);
      });
    }
    bar.hidden = false;
  }
  function render(id, file, alt) {
    const img = get(id);
    const path = "assets/img/cases/" + file + ".webp";
    img.alt = alt;
    img.src = path;
    const link = img.closest("a");
    if (link) link.href = path;
  }
  switches("ep-model", ({model}) => {
    render("ep-product", "epaper-"+model+"-front", front[model]);
    write("ep-caption", front[model]);
  });
  switches("ep-parts", ({model}) => {
    const [shell,board] = models[model];
    render("ep-shells", "epaper-"+model+"-shells", names[model]+" 的前壳和后壳");
    render("ep-board", "mid-board-"+model, names[model]+" 主板元件面");
    write("ep-board-label",board);
    write("ep-shell-label",shell);
  });
  let source = "shifted", camera = "front";
  function probe() {
    const corrected = source === "shifted";
    const alt = corrected ? "数字 2 完整可见" : "数字 2 左下的一竖被挡住";
    render("ep-probe","epaper-"+source+"-"+camera, names[source]+"，"+alt);
    write("ep-outcome",corrected ? "「2」的左下角露出来了" : "左边框压进了显示区");
    write("ep-left",corrected ? "留出 0.425 mm" : "挡住 1.475 mm");
    write("ep-right",corrected ? "留出 0.375 mm" : "留出 2.275 mm");
    write("ep-clip",corrected ? "0 mm³" : "31.6456 mm³");
    write("ep-must",corrected ? "16 / 16" : "15 / 16");
    write("ep-ts",corrected ? "76.97 / 100" : "0 / 100");
    write("ep-grade",corrected ? "63.28" : "54.95");
    get("ep-left").classList.toggle("ep-negative", !corrected);
  }
  switches("ep-copy",({state}) => { source = state; probe(); });
  switches("ep-crop",({view}) => { camera = view; probe(); });
})();
