// Play the demo script: each statement types itself, then its result appears.
//
// The page already contains the whole code and results. Characters not typed
// yet are painted transparent with the CSS Custom Highlight API, so the DOM,
// the copy button and assistive technologies always see the complete script.
// Everything on screen is a function of the elapsed time, which is what lets
// the reader scrub, jump to a call or move by result with the arrow keys.
// Browsers without that API, and visitors who prefer reduced
// motion, get the static version.

const DEMO_MS_PER_CHAR = 12;
const DEMO_PAUSE_AFTER_RESULT = 900;
// Longest step between two frames: a tab left in the background must resume
// where it was, not jump to the end.
const DEMO_MAX_FRAME = 100;

// One step per statement with a result. Its code is everything typed since the
// previous step; only the statement itself lights up.
function demoSchedule(demo, lines) {
  const chunks = [...demo.querySelectorAll(".ez-chunk")];
  const lasts = [...new Set(chunks.map((chunk) => Number(chunk.dataset.last)))];
  lasts.sort((a, b) => a - b);

  let time = 0;
  let line = 0;
  let typed = 0;
  return lasts.map((last) => {
    const results = chunks.filter((chunk) => Number(chunk.dataset.last) === last);
    const first = Number(results[0].dataset.first);
    const from = typed;
    for (; line < last; line += 1) typed += lines[line].textContent.length;
    const at = time + (typed - from) * DEMO_MS_PER_CHAR;
    const step = {
      label: lines[first - 1].textContent.split("(")[0].trim().split(" ").at(-1),
      first, last, results, from, to: typed, start: time, at,
      end: at + DEMO_PAUSE_AFTER_RESULT,
      lines: lines.slice(first - 1, last),
    };
    time = step.end;
    return step;
  });
}

function createDemoControls(duration, steps) {
  const controls = document.createElement("div");
  controls.className = "ez-demo__controls";
  const button = document.createElement("button");
  button.type = "button";
  button.className = "md-button";
  const slider = document.createElement("input");
  slider.type = "range";
  slider.max = duration;
  slider.setAttribute("aria-label", "Demo progress");
  const chapters = document.createElement("div");
  chapters.className = "ez-demo__chapters";
  const chapterButtons = steps.map(({ label, start, end }) => {
    const chapter = document.createElement("button");
    chapter.type = "button";
    chapter.textContent = label;
    // Space the chapters like the steps on the slider above them.
    chapter.style.flexGrow = end - start;
    return chapter;
  });
  chapters.append(...chapterButtons);
  controls.append(button, slider, chapters);
  return { controls, button, slider, chapterButtons };
}

function mountLoggingDemo(demo, pending, signal) {
  const code = demo.querySelector("pre > code");
  const lines = [...code.children];
  const steps = demoSchedule(demo, lines);
  const duration = steps.at(-1).end;

  const walker = document.createTreeWalker(code, NodeFilter.SHOW_TEXT);
  const nodes = [];
  let length = 0;
  while (walker.nextNode()) {
    nodes.push({ node: walker.currentNode, start: length });
    length += walker.currentNode.length;
  }
  const untyped = new Range();
  untyped.selectNodeContents(code);

  const { controls, button, slider, chapterButtons } =
    createDemoControls(duration, steps);
  demo.append(controls);

  let elapsed = duration;
  let previous = null;
  let frame = 0;
  let pointed = null;

  function renderCode(current) {
    if (!current) {
      pending.delete(untyped);
      return;
    }
    const share = Math.min((elapsed - current.start) / (current.at - current.start), 1);
    const typed = Math.floor(current.from + share * (current.to - current.from));
    const { node, start } = nodes.findLast((entry) => entry.start <= typed);
    untyped.setStart(node, typed - start);
    pending.add(untyped);
    // Only scrolls when the windows are stacked, where the code is cropped to
    // keep its results in sight.
    const line = lines.findLast((element) => element.contains(node)) ?? lines[0];
    code.scrollTop = line.offsetTop - code.offsetTop - code.clientHeight / 2;
  }

  function render() {
    const current = steps.find((step) => elapsed < step.end);
    renderCode(current);
    for (const step of steps) {
      const lit = step === (pointed ?? (elapsed >= step.at && current));
      for (const line of step.lines) line.classList.toggle("ez-lit", lit);
      for (const chunk of step.results) {
        chunk.classList.toggle("ez-chunk--pending", elapsed < step.at);
        chunk.classList.toggle("ez-lit", lit);
      }
    }

    const done = steps.filter((step) => elapsed >= step.at).length;
    slider.value = elapsed;
    slider.setAttribute("aria-valuetext", `Result ${done} of ${steps.length}`);
    const step = current ? steps.indexOf(current) : steps.length - 1;
    chapterButtons.forEach((chapter, index) =>
      chapter.toggleAttribute("aria-current", index === step),
    );
    const label = elapsed >= duration ? "Replay" : "Play";
    button.textContent = frame ? "Pause" : label;
  }

  function pause() {
    cancelAnimationFrame(frame);
    frame = 0;
    render();
  }

  function tick(now) {
    // Frame timestamps can predate play(), so time runs from the first frame.
    const delta = Math.min(now - (previous ?? now), DEMO_MAX_FRAME);
    elapsed = Math.min(elapsed + delta, duration);
    previous = now;
    frame = elapsed < duration ? requestAnimationFrame(tick) : 0;
    render();
  }

  function play() {
    cancelAnimationFrame(frame);
    if (elapsed >= duration) elapsed = 0;
    previous = null;
    pointed = null;
    frame = requestAnimationFrame(tick);
    render();
  }

  function seek(time) {
    elapsed = time;
    pause();
  }

  // An arrow key moves by one result: a millisecond would not be noticeable.
  function seekByKey(event) {
    const forward = ["ArrowRight", "ArrowUp"].includes(event.key);
    if (!forward && !["ArrowLeft", "ArrowDown"].includes(event.key)) return;
    event.preventDefault();
    const target = forward
      ? steps.find((step) => step.at > elapsed)?.at ?? duration
      : steps.findLast((step) => step.at < elapsed)?.at ?? 0;
    seek(target);
  }

  // Pointing at a statement or a result shows the other half, except while the
  // demo plays: it already lights them up in turn.
  function point({ target }) {
    const next = frame ? null : steps.find((step) =>
      [...step.lines, ...step.results].some((element) => element.contains(target)),
    ) ?? null;
    const visible = next && elapsed >= next.at ? next : null;
    if (visible === pointed) return;
    pointed = visible;
    render();
  }

  button.addEventListener("click", () => (frame ? pause() : play()), { signal });
  slider.addEventListener("input", () => seek(Number(slider.value)), { signal });
  slider.addEventListener("keydown", seekByKey, { signal });
  chapterButtons.forEach((chapter, index) =>
    chapter.addEventListener("click", () => {
      elapsed = steps[index].start;
      play();
    }, { signal }),
  );
  demo.addEventListener("pointerover", point, { signal });
  demo.addEventListener("pointerleave", point, { signal });

  // Start once, when the reader reaches the demo.
  const observer = new IntersectionObserver((entries) => {
    if (entries.some((entry) => entry.isIntersecting)) {
      observer.disconnect();
      if (!frame && elapsed >= duration) play();
    }
  }, { threshold: 0.35 });
  observer.observe(demo);
  render();

  signal.addEventListener("abort", () => {
    observer.disconnect();
    pointed = null;
    seek(duration);
    controls.remove();
  });
}

// document$ emits on every page load, including instant navigation. Each
// emission stops the demo of the page being left before mounting the new one.
let demoLifetime = new AbortController();

function mountLoggingDemos() {
  demoLifetime.abort();
  demoLifetime = new AbortController();
  const demos = document.querySelectorAll(".ez-demo");
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  if (!demos.length || still.matches || !("highlights" in CSS)) return;

  const pending = new Highlight();
  CSS.highlights.set("ez-untyped", pending);
  const { signal } = demoLifetime;
  demos.forEach((demo) => mountLoggingDemo(demo, pending, signal));
  still.addEventListener("change", () => demoLifetime.abort(), { signal });
}

document$.subscribe(mountLoggingDemos);
