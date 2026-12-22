// Turn the static snippet tabs into a form that writes the snippet.
//
// Tasks, defaults and templates come from the JSON embedded in the page,
// generated from the ezplog sources by .scripts/dev/generate_docs_widgets.py.

function pythonLiteral(value) {
  if (value === true) return "True";
  if (value === false) return "False";
  if (value === null) return "None";
  // Every JSON string escape is valid in a Python string literal.
  return JSON.stringify(value);
}

function conditionsMet(item, values) {
  return Object.entries(item.when ?? {}).every(([name, allowed]) =>
    allowed.includes(values[name]),
  );
}

// The three functions below follow the same rules as snippet_values(),
// render_snippet() and render_config() in generate_docs_widgets.py.
function snippetValues(task, answers) {
  const values = {};
  for (const { name, value } of task.fields) {
    const answer = answers[name];
    values[name] = answer === undefined || answer === "" ? value : answer;
  }
  return values;
}

function renderSnippet(task, answers) {
  const values = snippetValues(task, answers);
  const defaults = snippetValues(task, {});
  const isDefault = (name) => name && values[name] === defaults[name];
  return task.lines
    .filter((line) => !isDefault(line.unlessDefault) && conditionsMet(line, values))
    .map((line) =>
      line.text.replace(/\{(\w+)\}/g, (_, name) => pythonLiteral(values[name])),
    )
    .concat("")
    .join("\n");
}

function renderConfig(task, answers) {
  const values = snippetValues(task, answers);
  const content = { "log-dir": "." };
  for (const { name, key, value } of task.fields) {
    if (key && (name === "log_file" || values[name] !== value)) {
      content[key] = values[name];
    }
  }
  return `${JSON.stringify(content, null, 2)}\n`;
}

const SNIPPET_WORDS = {
  as: "k", def: "k", from: "k", import: "k", with: "k",
  False: "kc", None: "kc", True: "kc", false: "kc", null: "kc", true: "kc",
};

function snippetTokenClass(token, next) {
  if (token.startsWith("#")) return "c1";
  if (token.startsWith('"')) return next === ":" ? "nt" : "s2";
  return SNIPPET_WORDS[token] ?? (next === "(" ? "nf" : "n");
}

// Write a snippet into <code>, coloured with the Pygments classes the theme
// already styles. Tokens present before and after the change keep their element.
function writeSnippet(code, source) {
  const kept = new Map();
  for (const element of code.querySelectorAll("[data-token]")) {
    const same = kept.get(element.textContent) ?? [];
    kept.set(element.textContent, [...same, element]);
  }
  const parts = [];
  let end = 0;
  for (const { 0: token, index } of source.matchAll(/"(?:[^"\\]|\\.)*"|#.*|\w+/g)) {
    const gap = source.slice(end, index);
    end = index + token.length;
    const span = kept.get(token)?.shift() ?? document.createElement("span");
    span.className = snippetTokenClass(token, source[end]);
    span.dataset.token = "";
    span.textContent = token;
    parts.push(gap, span);
  }
  // The theme lays out the children of <code> as one grid row each.
  const block = document.createElement("span");
  block.append(...parts, source.slice(end));
  code.replaceChildren(block);
}

// Same, with the tokens gliding to their new place and the new ones fading in.
function morphSnippet(code, source) {
  const before = new Map();
  for (const token of code.querySelectorAll("[data-token]")) {
    before.set(token, token.getBoundingClientRect());
  }
  writeSnippet(code, source);
  if (!before.size || matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  for (const token of code.querySelectorAll("[data-token]")) {
    const from = before.get(token);
    const to = token.getBoundingClientRect();
    const start = from
      ? { transform: `translate(${from.x - to.x}px, ${from.y - to.y}px)` }
      : { opacity: 0 };
    token.animate([start, {}], { duration: 380, easing: "cubic-bezier(.2,.8,.2,1)" });
  }
}

function createChoices({ name, label, value, choices }) {
  const group = document.createElement("fieldset");
  const legend = document.createElement("legend");
  legend.textContent = label;
  const list = document.createElement("div");
  list.className = "ezplog-choices";
  choices.forEach((choice, index) => {
    const option = document.createElement("label");
    const radio = document.createElement("input");
    radio.type = "radio";
    radio.name = name;
    // The position, because a value can be null.
    radio.value = index;
    radio.checked = choice.value === value;
    const text = document.createElement("span");
    text.textContent = choice.label;
    option.append(radio, text);
    if (choice.detail) {
      const detail = document.createElement("small");
      detail.textContent = choice.detail;
      text.append(detail);
    }
    list.append(option);
  });
  group.append(legend, list);
  return group;
}

function createField(field) {
  if (field.choices) return createChoices(field);
  const label = document.createElement("label");
  const text = document.createElement("span");
  text.textContent = field.label;
  const input = document.createElement("input");
  input.name = field.name;
  if (typeof field.value === "boolean") {
    label.className = "ezplog-switch";
    input.type = "checkbox";
    input.setAttribute("role", "switch");
    input.checked = field.value;
  } else {
    label.className = "ezplog-text";
    input.type = "text";
    input.value = field.value;
    input.placeholder = field.value;
    input.spellcheck = false;
    input.autocomplete = "off";
  }
  label.append(text, input);
  return label;
}

function readField(form, { name, choices }) {
  const control = form.elements[name];
  if (choices) return choices[Number(control.value)].value;
  return control.type === "checkbox" ? control.checked : control.value;
}

function mountSnippetGenerator(generator) {
  // document$ may emit again for a page that is already set up.
  if (generator.querySelector("form")) return;

  const tasks = JSON.parse(generator.querySelector("script").textContent);
  const results = generator.querySelector(".ezplog-generator__results");
  const [python, config] = results.querySelectorAll("div.ezplog-window");
  const previews = [...results.querySelectorAll("[data-source]")];

  const form = document.createElement("form");
  const picker = createChoices({
    name: "task",
    label: "What do you want to do?",
    value: tasks[0].id,
    choices: tasks.map(({ id, label, detail }) => ({ value: id, label, detail })),
  });
  picker.className = "ezplog-generator__tasks";
  const options = document.createElement("div");
  options.className = "ezplog-generator__options";
  const notes = document.createElement("p");
  notes.className = "ezplog-generator__notes";
  notes.setAttribute("role", "status");
  form.append(picker, options);

  let task;
  let fields;

  function update(write) {
    const answers = Object.fromEntries(
      task.fields.map((field) => [field.name, readField(form, field)]),
    );
    const values = snippetValues(task, answers);
    task.fields.forEach((field, index) => {
      fields[index].hidden = !conditionsMet(field, values);
    });

    const source = renderSnippet(task, answers);
    write(python.querySelector("pre > code"), source);
    if (task.config) write(config.querySelector("pre > code"), renderConfig(task, answers));
    for (const preview of previews) preview.hidden = preview.dataset.source !== source;

    const text = task.notes
      .filter((note) => conditionsMet(note, values))
      .map((note) => note.text)
      .join(" ");
    // Announced by screen readers, so only touched when it changes.
    if (notes.textContent !== text) notes.textContent = text;
  }

  function selectTask(write) {
    task = tasks[Number(form.elements.task.value)];
    fields = task.fields.map(createField);
    options.replaceChildren(...fields);
    python.querySelector(".filename").textContent = task.file;
    config.hidden = !task.config;
    update(write);
  }

  picker.addEventListener("change", () => selectTask(morphSnippet));
  options.addEventListener("input", ({ target }) =>
    update(target.type === "text" ? writeSnippet : morphSnippet),
  );
  form.addEventListener("submit", (event) => event.preventDefault());

  selectTask(writeSnippet);
  generator.querySelector(".ezplog-generator__static").hidden = true;
  generator.prepend(form);
  form.after(notes);
  results.hidden = false;
}

document$.subscribe(() => {
  document.querySelectorAll(".ezplog-generator").forEach(mountSnippetGenerator);
});
