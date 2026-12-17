export const components = {
    pc: ['Program counter', 'Holds the byte address used for the next fetch.', 'Sequential PC + 4 or a control-flow target', 'Instruction byte address', 66, 84, '647356'],
    rom: ['Instruction memory', 'Finds the assembled 32-bit word at the current PC.', 'Instruction byte address', 'Encoded instruction word', 228, 84, '647356'],
    decode: ['Decoder', 'Separates the opcode and fields and identifies the instruction.', 'Encoded instruction word', 'Register indices, immediate and operation', 390, 84, '647356'],
    control: ['Control unit', 'Selects the conceptual register, memory and PC paths for the operation.', 'Decoded instruction and branch comparison', 'Path and write-enable choices', 552, 84, '9b3e21'],
    reg: ['Register file', 'Reads operands and accepts a result during write-back. x0 always reads zero.', 'Source and destination indices, write-back value', 'Up to two 32-bit operands', 228, 203, '9b6740'],
    imm: ['Immediate generator', 'Reconstructs split fields and sign-extends offsets when needed.', 'Immediate bits and instruction format', 'Decoded constant or byte offset', 390, 203, '9b6740'],
    alu: ['ALU', 'Computes results, compares operands and calculates addresses.', 'Register values or immediate and PC', 'Result, address or comparison outcome', 228, 323, '516949'],
    ram: ['Data memory', 'Loads or stores selected bytes in little-endian order.', 'Effective byte address, width and optional store value', 'Loaded bytes or committed store', 390, 323, 'a64d25'],
    wb: ['Write-back', 'Selects the value written to the destination register.', 'ALU result, memory result or return address', 'Destination value', 552, 323, '516949'],
};

export const routes = {
    'pc-rom': 'M128 84H166', 'rom-decode': 'M290 84H328', 'decode-control': 'M452 84H490',
    'decode-reg': 'M353 113V143H228V174', 'decode-imm': 'M390 113V174',
    'reg-alu': 'M228 232V294', 'imm-alu': 'M354 232V268H266V294',
    'pc-alu': 'M66 113V323H166', 'alu-ram': 'M290 323H328',
    'alu-wb': 'M228 352V371H552V352', 'ram-wb': 'M452 323H490',
    'wb-reg': 'M552 294V247H275V232', 'control-pc': 'M552 55V30H66V55',
    'control-wb': 'M552 113V294',
};

export function phases(event) {
    if (!event) return [];
    const d = event.details;
    const rows = [
        {title: 'Fetch', links: ['pc-rom'], text: `PC ${hex(event.address)} fetches ${hex(event.word)}.`, values: {'pc-rom': hex(event.address)}},
        {title: 'Decode', links: ['rom-decode', 'decode-control'], text: event.assembly, values: {'rom-decode': hex(event.word)}},
    ];
    const operands = d.sources.map(([register, value]) => `x${register}=${hex(value)}`);
    if (d.immediate !== null) operands.push(`imm=${d.immediate}`);
    const links = [];
    if (d.sources.length) links.push('decode-reg', 'reg-alu');
    if (d.immediate !== null) links.push('decode-imm', 'imm-alu');
    if (['auipc', 'jal'].includes(d.name) || d.branch !== null) links.push('pc-alu');
    const values = {
        'reg-alu': d.sources.map(([register, value]) => `x${register}: ${value | 0}`).join(', '),
        'imm-alu': d.immediate === null ? '' : String(d.immediate),
    };
    rows.push({title: 'Execute', links, values, text: `${d.name}: ${operands.join(' · ')}`});
    if (d.access) {
        const {kind, address, value, width, previous} = d.access;
        const change = kind === 'write' ? ` (was ${hex(previous)})` : '';
        rows.push({title: 'Memory', links: ['alu-ram'], values: {'alu-ram': hex(address)},
            text: `${kind} ${width} byte(s) at ${hex(address)} → ${hex(value)}${change}`});
    }
    if (d.destination !== null && d.destination !== 0) {
        rows.push({title: 'Write-back', links: [d.access ? 'ram-wb' : 'alu-wb', 'wb-reg'],
            values: {'wb-reg': `x${d.destination}: ${d.result | 0}`}, text: `x${d.destination} ← ${hex(d.result)}`});
    }
    const control = d.branch !== null || d.name === 'jal' || d.name === 'jalr';
    if (control) {
        const outcome = d.branch === null ? 'Jump' : d.branch ? 'Branch taken' : 'Branch not taken';
        rows.push({title: 'Control flow', links: ['control-pc'], values: {'control-pc': hex(d.next_pc)}, text: `${outcome}. PC ← ${hex(d.next_pc)}`});
    }
    return rows;
}

export function hex(value, digits = 8) {
    return '0x' + value.toString(16).toUpperCase().padStart(digits, '0');
}

export function makeDiagram(host) {
    const paths = Object.entries(routes).map(([id, path]) =>
        `<path data-route="${id}" d="${path}" marker-end="url(#arrow)"/>`).join('');
    const blocks = Object.entries(components).map(([id, [name, , , , x, y, color]]) =>
        `<g data-block="${id}" style="--node:#${color}"><rect x="${x - 62}" y="${y - 29}" width="124" height="58" rx="6"/>
        <text x="${x}" y="${y + 4}" text-anchor="middle">${name.length > 15 ?
            name.split(' ').map((word, i) =>
                `<tspan x="${x}" dy="${i === 0 ? -8 : 14}">${word}</tspan>`).join('') : name}</text></g>`).join('');
    host.innerHTML = `<svg viewBox="0 0 620 392" role="img" aria-label="Conceptual RISC-V paths linking PC, instruction memory, decoder, registers, ALU, data memory and write-back">
    <defs><marker id="arrow" orient="auto" markerWidth="6" markerHeight="6" refX="5.5" refY="3"><path d="M0 0L6 3L0 6Z" fill="context-stroke"/></marker></defs>
    ${paths}${blocks}</svg><p class="legend"><span>→ Active data path</span><span>– – Control / next PC</span></p>`;
    return links => {
        const active = new Set(links.flatMap(link => link.split('-')));
        for (const path of host.querySelectorAll('[data-route]')) {
            path.classList.toggle('active', links.includes(path.dataset.route));
        }
        for (const block of host.querySelectorAll('[data-block]')) {
            block.classList.toggle('active', active.has(block.dataset.block));
        }
    };
}
