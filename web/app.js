import {components, hex, makeDiagram, phases} from './datapath.js';
import {analogies} from './analogies.js';

const $ = id => document.getElementById(id);
const editor = $('source');
const diagram = makeDiagram($('flow'));
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const examples = [
    ['datapath', 'From registers to memory', 'Beginner', 'Add two values and follow the result into memory.', 'a0 = a1 = 12; word at 0x20 = 12'],
    ['fibonacci', 'Fibonacci loop', 'Intermediate', 'Step through a loop with a changing branch outcome.', 'a0 = 55'],
    ['bytes', 'Little-endian bytes', 'Intermediate', 'Compare signed and unsigned loads from the same word.', 'a0 = 128; a1 = −128; a2 = 4660'],
    ['loop', 'Sum and store', 'Beginner', 'Accumulate values and inspect a higher memory address.', 't1 = t2 = 3; word at 0x10000 = 3'],
    ['call', 'Call and return', 'Intermediate', 'Track the link register and indirect return target.', 't0 = t1 = 8; ra = 8'],
    ['logic', 'Bitwise operations', 'Intermediate', 'Follow logical operations and a signed comparison.', 'a0 = 1; a1 = 536870911'],
    ['input', 'Original course demo', 'Beginner', 'Observe the original course-specific halt convention.', 'x3 = 15; word at 0 = 15'],
];

let worker, requestId = 0;
const pending = new Map();
let runtimeReady = false, busy = false, playing = false, runToken = 0;
let state = null, listing = [], aliases = [], inspected = null, memoryAddress = 32;
let dirty = true, pausedAt = null, sourceTicket = 0;
let paintedSource = null, paintedLine = null;
let history = [], lastEvent = null, animation = [], phaseIndex = -1, phaseTimer = 0;
let labModel, exploreModel, heroModel, graphics, exploded = false, labels = true;
const breakpoints = new Set();

function buttonState() {
    $('assemble').disabled = !runtimeReady || busy || playing;
    const canExecute = runtimeReady && state && !dirty && !busy;
    $('run').disabled = !canExecute || playing || state.status !== 'ready';
    $('step').disabled = !canExecute || playing || state.status !== 'ready';
    $('pause').disabled = !playing;
    $('back').disabled = !canExecute || playing || !state.history;
    $('reset').disabled = !canExecute || playing;
    $('seed').disabled = !canExecute || playing || state.total > 0;
}

function setError(message = '') {
    $('error').textContent = message;
    $('error').hidden = !message;
}

function request(command, payload = {}) {
    return new Promise((resolve, reject) => {
        if (!runtimeReady) { reject(new Error('Python is still loading')); return; }
        const id = ++requestId;
        pending.set(id, {resolve, reject});
        worker.postMessage({id, command, address: memoryAddress, ...payload});
    });
}

function setStatus(message) {
    const status = $('status');
    status.textContent = message;
    const tones = {
        completed: 'success', 'legacy halt': 'success',
        'Source changed · assemble': 'warning', 'instruction limit': 'warning',
        error: 'error', 'Assembly error': 'error', 'Runtime unavailable': 'error',
    };
    status.dataset.tone = tones[message] ?? (message.startsWith('Breakpoint') ? 'warning' : '');
}

function startupError(message) {
    runtimeReady = false;
    stop();
    setError(message);
    setStatus('Runtime unavailable');
    for (const task of pending.values()) task.reject(new Error(message));
    pending.clear();
    buttonState();
}

try {
    worker = new Worker('./worker.js');
    worker.onerror = () => startupError('The Python worker failed. Serve the staged website over HTTP and verify its runtime files.');
    worker.onmessage = ({data}) => {
        if (data.ready) {
            runtimeReady = true;
            setStatus('Ready to assemble');
            buttonState();
            initializeJourney();
            initialSource.then(() => {
                if (!state && !busy && editor.value.trim()) assemble();
            });
        } else if (data.startupError) {
            startupError(data.startupError);
        } else {
            const task = pending.get(data.id);
            pending.delete(data.id);
            if (data.error) task?.reject(new Error(data.error));
            else task?.resolve(data.result);
        }
    };
} catch (error) {
    startupError(error.message);
}

function paintSource() {
    const target = $('syntax');
    const currentLine = !dirty ? listing[state?.pc / 4]?.line : null;
    if (paintedSource === editor.value) {
        if (paintedLine !== null) target.children[paintedLine - 1]?.classList.remove('current');
        if (currentLine) target.children[currentLine - 1]?.classList.add('current');
        paintedLine = currentLine ?? null;
        return;
    }
    paintedSource = editor.value;
    paintedLine = currentLine ?? null;
    target.replaceChildren();
    const lines = editor.value.split('\n');
    for (const [index, line] of lines.entries()) {
        const row = document.createElement('span');
        row.className = 'code-line';
        row.classList.toggle('current', index + 1 === currentLine);
        const tokens = /#.*$|[\w.$]+(?=\s*:)|-?(?:0x[\da-f]+|0b[01]+|\d+)\b|[a-z_.$][\w.$]*/gi;
        const register = /^(?:x(?:[12]?\d|3[01])|zero|ra|sp|gp|tp|fp|t[0-6]|s(?:10|11|\d)|a[0-7]|mstatus)$/i;
        let offset = 0;
        let expectsOpcode = true;
        for (const match of line.matchAll(tokens)) {
            const [value] = match;
            row.append(line.slice(offset, match.index));
            offset = match.index + value.length;
            let kind;
            if (value.startsWith('#')) kind = 'comment';
            else if (line.slice(offset).trimStart().startsWith(':')) kind = 'label';
            else if (expectsOpcode) {
                kind = value.startsWith('.') ? 'directive' : 'opcode';
                expectsOpcode = false;
            } else if (register.test(value)) kind = 'register';
            else if (/^-?\d/.test(value)) kind = 'immediate';
            else kind = 'label';
            const token = document.createElement('span');
            token.className = 'syn-' + kind;
            token.textContent = value;
            row.append(token);
        }
        row.append(line.slice(offset));
        target.append(row);
    }
    syncEditor();
}

function syncEditor() {
    $('syntax').scrollTop = editor.scrollTop;
    $('syntax').scrollLeft = editor.scrollLeft;
}

function markDirty() {
    dirty = true;
    stop();
    setStatus('Source changed · assemble');
    paintSource();
    renderListing();
    buttonState();
}

editor.oninput = () => {
    sourceTicket++;
    markDirty();
};
editor.onscroll = syncEditor;
for (const event of ['keyup', 'click', 'select']) {
    editor.addEventListener(event, () => {
        $('source-line').textContent = 'Line ' + editor.value.slice(0, editor.selectionStart).split('\n').length;
    });
}
$('legacy').onchange = markDirty;
$('limit').onchange = markDirty;

function tab(id) {
    for (const button of document.querySelectorAll('[data-tab]')) {
        const active = button.dataset.tab === id;
        button.setAttribute('aria-pressed', active);
        $(button.dataset.tab).hidden = !active;
    }
}
for (const button of document.querySelectorAll('[data-tab]')) button.onclick = () => tab(button.dataset.tab);

function cell(row, value) {
    const item = document.createElement('td');
    item.textContent = value;
    row.append(item);
}

function number(input) {
    const value = input.trim();
    if (!/^(?:[+-]?\d+|0[xX][\da-fA-F]+|0[bB][01]+)$/.test(value)) throw new Error('Enter a decimal, hex or binary integer.');
    const result = Number(value);
    if (!Number.isSafeInteger(result)) throw new Error('Integer is outside the supported range.');
    return result;
}

function renderListing() {
    const rows = $('listing-rows');
    rows.replaceChildren();
    for (const [index, info] of listing.entries()) {
        const address = index * 4;
        const row = document.createElement('div');
        row.className = 'listing-row';
        row.classList.toggle('current', !dirty && address === state?.pc);
        const marker = document.createElement('button');
        marker.className = 'breakpoint';
        marker.textContent = breakpoints.has(address) ? '●' : '○';
        marker.setAttribute('aria-label', 'Breakpoint at ' + hex(address));
        marker.setAttribute('aria-pressed', breakpoints.has(address));
        marker.onclick = () => {
            if (breakpoints.has(address)) breakpoints.delete(address);
            else breakpoints.add(address);
            renderListing();
            rows.children[index]?.firstElementChild.focus();
        };
        const item = document.createElement('button');
        item.className = 'listing-info';
        for (const value of [hex(address), hex(info.word), info.assembly]) {
            const part = document.createElement('span');
            part.textContent = value;
            item.append(part);
        }
        item.onclick = () => { showEncoding(info); tab('encoding'); };
        row.append(marker, item);
        rows.append(row);
    }
}

function renderRegisters() {
    const rows = $('registers');
    rows.replaceChildren();
    const mode = $('radix').value;
    for (const [index, value] of (state?.registers ?? Array(32).fill(0)).entries()) {
        const row = document.createElement('div');
        const name = document.createElement('span');
        const output = document.createElement('output');
        name.textContent = `x${index}  ${aliases[index] || ''}`;
        const signed = value | 0;
        output.textContent = mode === 'hex' ? hex(value) : mode === 'binary' ?
            value.toString(2).padStart(32, '0') : mode === 'signed' ? signed : value;
        row.classList.toggle('changed', lastEvent?.register?.[0] === index);
        row.append(name, output);
        rows.append(row);
    }
}

function renderState() {
    if (!state) return;
    $('pc').value = hex(state.pc);
    if (!dirty) setStatus(playing ? 'Running' : pausedAt !== null ? 'Breakpoint · ' + hex(pausedAt) : state.status);
    renderRegisters();
    paintSource();
    const previous = $('listing-rows').querySelector('.current');
    previous?.classList.remove('current');
    if (!dirty) $('listing-rows').children[state.pc / 4]?.classList.add('current');
    const memory = $('memory-rows');
    memory.replaceChildren();
    for (const [index, word] of state.memory.entries()) {
        const address = state.memoryBase + index * 4;
        const row = document.createElement('tr');
        const access = lastEvent?.details.access;
        row.classList.toggle('changed', Boolean(access && (access.address & ~3) === (address | 0)));
        cell(row, hex(address)); cell(row, hex(word)); cell(row, word);
        for (let byte = 0; byte < 4; byte++) cell(row, hex((word >>> (byte * 8)) & 255, 2));
        memory.append(row);
    }
    $('log-rows').replaceChildren();
    for (const entry of history.filter(Boolean).reverse().slice(0, 80)) {
        const item = document.createElement('li');
        item.textContent = `${hex(entry.address)} · ${entry.assembly} → ${hex(entry.details.next_pc)}`;
        $('log-rows').append(item);
    }
    $('stat-rows').replaceChildren();
    const metrics = {'Instructions executed': state.total, 'Register writes': state.writes, ...state.categories,
        'Branches taken': state.taken, 'Branches not taken': state.categories.Branch - state.taken};
    for (const [label, value] of Object.entries(metrics)) {
        const line = document.createElement('p');
        const count = document.createElement('strong');
        count.textContent = value;
        line.append(count, ' ' + label);
        $('stat-rows').append(line);
    }
    buttonState();
}

const fields = {
    R: [['funct7', 7], ['rs2', 5], ['rs1', 5], ['funct3', 3], ['rd', 5], ['opcode', 7]],
    I: [['imm[11:0]', 12], ['rs1', 5], ['funct3', 3], ['rd', 5], ['opcode', 7]],
    S: [['imm[11:5]', 7], ['rs2', 5], ['rs1', 5], ['funct3', 3], ['imm[4:0]', 5], ['opcode', 7]],
    B: [['imm[12|10:5]', 7], ['rs2', 5], ['rs1', 5], ['funct3', 3], ['imm[4:1|11]', 5], ['opcode', 7]],
    U: [['imm[31:12]', 20], ['rd', 5], ['opcode', 7]],
    J: [['imm[20|10:1|11|19:12]', 20], ['rd', 5], ['opcode', 7]],
};
const fieldHelp = {funct7: 'Distinguishes operations sharing an opcode and funct3.',
    funct3: 'Identifies an operation within an opcode family.', rs1: 'First source register index.',
    rs2: 'Second source register index.', rd: 'Destination register index.',
    opcode: 'Identifies the instruction family.', shamt: 'Shift distance, in bits.'};

function showEncoding(info) {
    inspected = info;
    $('bits').replaceChildren();
    $('copy-actions').hidden = !info;
    $('copy-status').textContent = '';
    $('bit-help').textContent = '';
    if (!info) {
        $('encoded').textContent = 'Select an assembled instruction or enter a machine word.';
        return;
    }
    const bits = info.word.toString(2).padStart(32, '0');
    $('encoded').textContent = `${info.assembly} · ${info.form}-type · ${hex(info.word)}`;
    let start = 0;
    const layout = ['slli', 'srli', 'srai'].includes(info.name)
        ? [['funct7', 7], ['shamt', 5], ...fields.I.slice(1)] : fields[info.form];
    for (const [name, width] of layout) {
        const group = document.createElement('button');
        group.className = 'bit-field';
        const label = document.createElement('small');
        label.textContent = name;
        const digits = bits.slice(start, start + width);
        const end = 32 - start - width;
        const range = end === 31 - start ? `${end}` : `${31 - start}:${end}`;
        group.append(label, digits);
        const explanation = fieldHelp[name] || (['B', 'J'].includes(info.form)
            ? `The split fields reassemble into byte offset ${info.immediate}. Bit 0 is implicit zero.`
            : info.form === 'U' ? `Value ${info.immediate} occupies the upper 20 bits; the low 12 bits are zero.`
                : `The decoded signed immediate is ${info.immediate}. Its top bit is the two’s-complement sign.`);
        const explain = () => {
            $('bit-help').textContent = `${name}, bits ${range}, raw value ${parseInt(digits, 2)}. ${explanation}`;
        };
        group.onclick = explain;
        group.onfocus = explain;
        group.onpointerenter = explain;
        $('bits').append(group);
        start += width;
    }
}

$('decode').onsubmit = async event => {
    event.preventDefault();
    try { showEncoding(await request('decode', {word: $('word').value})); }
    catch (error) { $('bit-help').textContent = error.message; }
};
for (const [id, format] of [['copy-bin', word => word.toString(2).padStart(32, '0')], ['copy-hex', hex]]) {
    $(id).onclick = async () => {
        try {
            await navigator.clipboard.writeText(format(inspected.word));
            $('copy-status').textContent = 'Copied';
        } catch {
            $('copy-status').textContent = 'Clipboard unavailable in this browser context.';
        }
    };
}

function updateBeginnerPath() {
    const items = animation.map((phase, index) => {
        const item = document.createElement('li');
        item.dataset.index = index;
        const title = document.createElement('strong');
        title.textContent = phase.title;
        item.append(title, ' ' + phase.text);
        return item;
    });
    $('beginner-path').replaceChildren(...items);
}

function setPhase(index) {
    phaseIndex = index;
    const phase = animation[index];
    const links = phase?.links ?? [];
    diagram(links);
    labModel?.highlight(links, !$('skip').checked && !$('flow').classList.contains('paused'), phase?.values);
    for (const item of $('beginner-path').children) item.classList.toggle('current', Number(item.dataset.index) === index);
    $('phase').textContent = phase ? `${phase.title} · ${index + 1}/${animation.length}` : 'Conceptual execution path';
    $('event').textContent = phase?.text ?? (state?.error || 'Step to trace an instruction through the processor.');
    $('animation').disabled = !animation.length;
}
function stopAnimation() {
    clearInterval(phaseTimer);
    phaseTimer = 0;
    $('flow').classList.add('paused');
    labModel?.highlight(animation[phaseIndex]?.links ?? [], false, animation[phaseIndex]?.values);
    $('animation').textContent = 'Replay path';
}
function startAnimation() {
    stopAnimation();
    $('flow').classList.remove('paused');
    if (!animation.length || $('skip').checked || reduced.matches) {
        setPhase(animation.length - 1);
        return;
    }
    setPhase(0);
    $('animation').textContent = 'Pause path';
    phaseTimer = setInterval(() => {
        if (phaseIndex + 1 >= animation.length) stopAnimation();
        else setPhase(phaseIndex + 1);
    }, Math.max(65, 230 - Number($('speed').value) * 16));
}
$('animation').onclick = () => phaseTimer ? stopAnimation() : startAnimation();
$('skip').onchange = startAnimation;

async function assemble() {
    if (busy || playing || !runtimeReady) return;
    busy = true;
    buttonState();
    setError();
    const source = editor.value;
    const limit = Number($('limit').value);
    const legacy = $('legacy').checked;
    try {
        const result = await request('assemble', {source, limit, legacy});
        state = result;
        listing = result.listing;
        aliases = result.aliases;
        dirty = source !== editor.value || limit !== Number($('limit').value) || legacy !== $('legacy').checked;
        breakpoints.clear();
        pausedAt = null;
        history = [];
        lastEvent = null;
        animation = [];
        updateBeginnerPath();
        stopAnimation();
        setPhase(-1);
        showEncoding(null);
        renderListing();
        renderState();
    } catch (error) {
        setError(error.message);
        setStatus('Assembly error');
        dirty = true;
    } finally {
        busy = false;
        buttonState();
    }
}

function stop() {
    playing = false;
    runToken++;
    if (state && !dirty) setStatus(state.status);
    buttonState();
}

async function change(command, payload) {
    if (!state || busy || dirty) return;
    const fromRun = playing;
    busy = true;
    buttonState();
    try {
        const result = await request(command, payload);
        state = result;
        if (command === 'step') {
            history.push(result.event);
            if (history.length > 512) history.shift();
            lastEvent = result.event;
        } else if (command === 'back') {
            history.pop();
            lastEvent = history.at(-1) ?? null;
        } else if (command === 'reset') {
            history = [];
            lastEvent = null;
        }
        if (['step', 'back', 'reset'].includes(command)) {
            animation = phases(lastEvent);
            updateBeginnerPath();
            if (command === 'step' && (!fromRun || playing)) startAnimation();
            else { stopAnimation(); setPhase(animation.length - 1); }
        }
        setError(state.error);
        renderState();
    } catch (error) {
        setError(error.message);
        stop();
    } finally {
        busy = false;
        buttonState();
    }
}

async function run() {
    if (!state || state.status !== 'ready' || playing || dirty || busy) return;
    const token = ++runToken;
    playing = true;
    setStatus('Running');
    buttonState();
    while (playing && !dirty && token === runToken && state.status === 'ready') {
        if (breakpoints.has(state.pc) && pausedAt !== state.pc) {
            pausedAt = state.pc;
            stop();
            renderState();
            return;
        }
        pausedAt = null;
        await change('step');
        const fast = $('skip').checked || reduced.matches;
        const delay = fast ? 28 : Math.max(65, 230 - Number($('speed').value) * 16) * animation.length;
        if (playing && state.status === 'ready') await new Promise(resolve => setTimeout(resolve, delay));
    }
    if (token === runToken) stop();
}

$('assemble').onclick = assemble;
$('run').onclick = run;
$('pause').onclick = () => { stop(); stopAnimation(); };
$('step').onclick = () => { pausedAt = null; change('step'); };
$('back').onclick = () => { pausedAt = null; change('back'); };
$('reset').onclick = () => { pausedAt = null; change('reset'); };
$('radix').onchange = renderRegisters;
document.addEventListener('keydown', event => {
    if (event.altKey || event.ctrlKey || event.metaKey || event.repeat ||
        event.target.closest('input,textarea,select,button,summary,a,[contenteditable]')) return;
    const id = {s: 'step', b: 'back', r: playing ? 'pause' : 'run'}[event.key.toLowerCase()];
    if (id) $(id).click();
});

async function memoryAction(command) {
    if (!state || dirty || playing || busy) { setError('Pause and assemble before inspecting memory.'); return; }
    try {
        const address = number($('address').value);
        if (address < 0 || address > 0xFFFFFFE0 || address % 4) throw new Error('Enter an aligned address through 0xFFFFFFE0.');
        const value = command === 'seed' ? number($('seed-value').value) : undefined;
        memoryAddress = address;
        await change(command, {value});
    } catch (error) {
        setError(error.message);
    }
}
$('memory-form').onsubmit = event => { event.preventDefault(); memoryAction('state'); };
$('seed').onclick = () => memoryAction('seed');
$('import').onchange = async () => {
    const file = $('import').files[0];
    if (!file) return;
    if (file.size > 100_000) { setError('Assembly files must be at most 100 KB.'); return; }
    sourceTicket++;
    editor.value = await file.text();
    $('import').value = '';
    markDirty();
};
$('export').onclick = () => {
    const url = URL.createObjectURL(new Blob([editor.value], {type: 'text/plain'}));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'program.asm';
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
};

async function loadExample(id, launch = false) {
    const ticket = ++sourceTicket;
    try {
        const response = await fetch('./examples/' + id + '.asm');
        if (!response.ok) throw new Error('Could not load the selected example.');
        const source = await response.text();
        if (ticket !== sourceTicket) return;
        stop();
        $('program').value = id;
        editor.value = source;
        $('legacy').checked = id === 'input';
        memoryAddress = id === 'loop' ? 0x10000 : id === 'datapath' ? 32 : 0;
        $('address').value = hex(memoryAddress);
        markDirty();
        if (launch) location.hash = 'lab';
        while (busy && ticket === sourceTicket) await new Promise(resolve => setTimeout(resolve, 30));
        if (runtimeReady && ticket === sourceTicket) await assemble();
    } catch (error) { setError(error.message); }
}

for (const [id, name, difficulty, description, expected] of examples) {
    $('program').append(new Option(name, id));
    const article = document.createElement('article');
    const label = document.createElement('small');
    const title = document.createElement('h3');
    const intro = document.createElement('p');
    const output = document.createElement('code');
    const button = document.createElement('button');
    label.textContent = difficulty; title.textContent = name; intro.textContent = description; output.textContent = expected;
    button.textContent = 'Open in simulator ↗';
    button.onclick = () => loadExample(id, true);
    article.append(label, title, intro, output, button);
    $('example-list').append(article);
}
$('program').onchange = () => loadExample($('program').value);
const initialSource = loadExample('datapath');

const lessons = [
    ['ISA and processor', 'An ISA defines the instructions a program can use and the visible effects they have. Different processor implementations can execute the same instruction words.', 'datapath'],
    ['Registers and arithmetic', 'Registers hold 32-bit values. Read t0 and t1 before stepping add, then look at a0. The register x0 always reads as zero, even when named as the destination.', 'datapath'],
    ['Encoding', 'Assemble the demo and click add in Machine code. The opcode identifies its family, while rs1, rs2 and rd identify the operands.', 'datapath'],
    ['Memory and byte order', 'Step through the store. The lowest address holds 0x80, the least significant byte. lb sign-extends it to −128, while lbu returns 128.', 'bytes'],
    ['Branches and the PC', 'Each instruction occupies four bytes. A taken bne adds its offset to the current PC. A fall-through advances the PC by four.', 'fibonacci'],
    ['Functions and returns', 'jal writes the following instruction address to ra. jalr reads ra to return to that address. Watch PC and ra in the call example.', 'call'],
];
for (const [title, explanation, example] of lessons) {
    const section = document.createElement('details');
    const summary = document.createElement('summary');
    const copy = document.createElement('p');
    const button = document.createElement('button');
    summary.textContent = title; copy.textContent = explanation; button.textContent = 'Load lesson example';
    button.onclick = () => loadExample(example, true);
    section.append(summary, copy, button);
    $('lessons').append(section);
}

let demoEvent = null;
let journeyLinks = [];
async function initializeJourney() {
    try {
        demoEvent = await request('lesson');
        const steps = phases(demoEvent);
        const host = $('journey-phases');
        host.replaceChildren();
        for (const [index, phase] of steps.entries()) {
            const button = document.createElement('button');
            const title = document.createElement('strong');
            const values = document.createElement('span');
            title.textContent = phase.title;
            values.textContent = phase.text;
            button.append(title, values);
            const activate = () => {
                journeyLinks = phase.links;
                heroModel?.highlight(journeyLinks);
                for (const child of host.children) child.setAttribute('aria-pressed', child === button);
            };
            button.onclick = activate;
            button.onfocus = activate;
            host.append(button);
            if (index === 0) activate();
        }
        const observer = new IntersectionObserver(([entry]) => {
            if (!entry.isIntersecting || reduced.matches) return;
            host.classList.add('entered');
            observer.disconnect();
        }, {threshold: 0.3});
        observer.observe(host);
    } catch (error) {
        $('journey-phases').textContent = error.message;
    }
}
$('prediction').onsubmit = event => {
    event.preventDefault();
    if (!demoEvent) {
        $('prediction-result').textContent = 'The live lesson is still loading.';
        return;
    }
    const answer = demoEvent.details.result;
    $('prediction-result').textContent = Number($('prediction-value').value) === answer
        ? 'Correct. The ALU writes ' + answer + ' to a0.'
        : 'The simulated result is ' + answer + '. The ALU adds the two register values.';
};

function selectComponent(id) {
    const [title, description, input, output] = components[id];
    $('component-picker').value = id;
    $('component-title').textContent = title;
    $('component-copy').textContent = description;
    $('component-analogy').textContent = analogies[id];
    $('component-in').textContent = input;
    $('component-out').textContent = output;
    exploreModel?.select(id);
}
for (const [id, [title]] of Object.entries(components)) $('component-picker').append(new Option(title, id));
$('component-picker').onchange = () => selectComponent($('component-picker').value);
selectComponent('pc');
$('explode').onclick = () => {
    exploded = !exploded;
    exploreModel?.explode(exploded);
    $('explode').textContent = exploded ? 'Assemble view' : 'Explode view';
};
$('camera').onclick = () => exploreModel?.reset();
$('labels').onclick = () => {
    labels = !labels;
    $('labels').setAttribute('aria-pressed', labels);
    exploreModel?.labels(labels);
};
$('view').onchange = async () => {
    let mode = $('view').value;
    if (mode === '3d' && !labModel) {
        try {
            const {processor} = await graphics;
            if ($('view').value !== '3d') return;
            $('lab-scene').hidden = false;
            labModel = processor($('lab-scene'));
            labModel.highlight(animation[phaseIndex]?.links ?? [], Boolean(phaseTimer), animation[phaseIndex]?.values);
        } catch {
            mode = '2d';
            $('view').value = mode;
            setError('WebGL is unavailable. The 2D datapath is available.');
        }
    }
    $('flow').hidden = mode !== '2d';
    $('lab-scene').hidden = mode !== '3d';
    $('beginner-path').hidden = mode !== 'simple';
};
$('flow').addEventListener('click', event => {
    const block = event.target.closest('[data-block]');
    if (block) selectComponent(block.dataset.block);
});

graphics = import('./processor.js');
graphics.then(({processor}) => {
    try {
        heroModel = processor($('hero-scene'), {hero: true, onSelect(id) {
            selectComponent(id);
            location.hash = 'architecture';
        }});
        $('hero-scene').classList.add('rendered');
        if (journeyLinks.length) heroModel.highlight(journeyLinks);
        exploreModel = processor($('explore-scene'), {onSelect: selectComponent});
        $('explore-scene').classList.add('rendered');
        for (const [id, delta] of [['zoom-in', -2], ['zoom-out', 2]]) {
            $(id).disabled = false;
            $(id).onclick = () => exploreModel.zoom(delta);
        }
    } catch {
        $('explore-scene').querySelector('p').textContent = 'WebGL unavailable. Explore components using the selector.';
        $('explode').disabled = $('camera').disabled = $('labels').disabled = true;
    }
}, () => {
    $('explore-scene').querySelector('p').textContent = 'The 3D module could not load. Use the component selector.';
    $('explode').disabled = $('camera').disabled = $('labels').disabled = true;
});

renderRegisters();
buttonState();
