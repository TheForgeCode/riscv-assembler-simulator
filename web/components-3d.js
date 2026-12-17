import * as THREE from './vendor/three/three.module.min.js';

const ink = 0x263531;
const ivory = 0xf1e2ba;
const orange = 0xcc552f;
const brass = 0xc18b4b;

function mesh(group, geometry, color, x, y, z) {
    const part = new THREE.Mesh(geometry, new THREE.MeshStandardMaterial({
        color, roughness: 0.66, metalness: 0.08,
    }));
    part.position.set(x, y, z);
    group.add(part);
    return part;
}

function box(group, color, width, height, depth, x, y, z) {
    return mesh(group, new THREE.BoxGeometry(width, height, depth), color, x, y, z);
}

function cylinder(group, color, radius, height, x, y, z) {
    return mesh(group, new THREE.CylinderGeometry(radius, radius, height, 28), color, x, y, z);
}

function outline(group, points, depth, color, y) {
    const shape = new THREE.Shape();
    shape.moveTo(...points[0]);
    for (const point of points.slice(1)) shape.lineTo(...point);
    shape.closePath();
    const geometry = new THREE.ExtrudeGeometry(shape, {depth, bevelEnabled: false});
    geometry.rotateX(-Math.PI / 2);
    return mesh(group, geometry, color, 0, y, 0);
}

function addressDial(group) {
    cylinder(group, ink, .51, .2, 0, .12, 0);
    cylinder(group, brass, .44, .13, 0, .28, 0);
    cylinder(group, ivory, .38, .04, 0, .37, 0);
    for (let tick = 0; tick < 8; tick++) {
        const angle = tick * Math.PI / 4;
        const mark = box(group, ink, .025, .012, .085, Math.sin(angle) * .29, .398, Math.cos(angle) * .29);
        mark.rotation.y = angle;
    }
    const needle = box(group, orange, .068, .033, .4, .10, .43, -.07);
    needle.rotation.y = -.95;
    cylinder(group, orange, .06, .09, 0, .44, 0);
}

function instructionReel(group) {
    box(group, ink, 1.08, .2, .72, 0, .12, 0);
    for (const x of [-.27, .27]) {
        cylinder(group, brass, .205, .12, x, .29, 0);
        cylinder(group, ivory, .15, .045, x, .37, 0);
        for (let hole = 0; hole < 3; hole++) {
            const angle = hole * 2 * Math.PI / 3;
            cylinder(group, ink, .035, .016, x + .09 * Math.sin(angle), .405, .09 * Math.cos(angle));
        }
    }
    box(group, ivory, .55, .035, .11, 0, .295, .19);
}

function sortingGate(group) {
    box(group, ink, 1.07, .16, .7, 0, .10, 0);
    outline(group, [[-.58,.33],[.58,.33],[.22,-.14],[.22,-.40],[-.22,-.40],[-.22,-.14]], .22, orange, .19);
    for (const x of [-.25, 0, .25]) box(group, ivory, .075, .045, .22, x, .43, -.13);
}

function switchBank(group) {
    box(group, brass, 1.16, .26, .78, 0, .15, 0);
    for (const [index, x] of [-.33, 0, .33].entries()) {
        box(group, ink, .19, .05, .52, x, .30, 0);
        const switchLever = box(group, ivory, .068, .34, .065, x, .47, index === 1 ? .06 : -.06);
        switchLever.rotation.x = index === 1 ? -.36 : .36;
        cylinder(group, orange, .082, .11, x, .62, index === 1 ? .12 : -.12);
    }
}

function registerDrawers(group) {
    for (const x of [-.37, 0, .37]) {
        box(group, 0x384536, .32, .44, .81, x, .24, 0);
        box(group, brass, .26, .026, .73, x, .47, 0);
        for (const y of [.14, .33]) {
            box(group, ivory, .27, .15, .055, x, y, .423);
            box(group, ink, .112, .035, .044, x, y, .469);
        }
    }
}

function steppedGauge(group) {
    for (let step = 0; step < 5; step++) {
        const height = .12 + .1 * step;
        box(group, step === 4 ? orange : brass, .21, height, .60, (step - 2) * .21, height / 2, 0);
    }
    box(group, ink, 1.16, .08, .68, 0, .06, 0);
}

function calculator(group) {
    outline(group, [[-.64,.46],[-.27,.46],[0,.15],[.27,.46],[.64,.46],[.43,-.40],[-.43,-.40]], .28, orange, .14);
    box(group, ivory, .48, .035, .075, 0, .437, .15);
    box(group, ivory, .075, .035, .37, 0, .437, .15);
    for (const x of [-.45, .45]) box(group, brass, .11, .09, .23, x, .17, -.47);
    box(group, brass, .19, .09, .26, 0, .17, .46);
}

function memoryStack(group) {
    for (const y of [.09, .28, .47]) {
        box(group, 0x526650, 1.03, .12, .73, 0, y, 0);
        for (const x of [-.34, 0, .34]) box(group, brass, .18, .038, .115, x, y, .39);
    }
    for (const x of [-.24, .24]) {
        for (const z of [-.15, .15]) box(group, ink, .28, .072, .19, x, .57, z);
    }
}

function returnChute(group) {
    outline(group, [[-.62,.21],[.13,.21],[.13,.40],[.65,0],[.13,-.40],[.13,-.21],[-.62,-.21]], .20, brass, .13);
    for (const z of [-.18, .18]) box(group, ink, .67, .14, .08, -.23, .37, z);
    box(group, ivory, .26, .08, .22, -.25, .35, 0);
}

const builders = {
    pc: addressDial, rom: instructionReel, decode: sortingGate, control: switchBank,
    reg: registerDrawers, imm: steppedGauge, alu: calculator, ram: memoryStack, wb: returnChute,
};

export function buildComponent(group, id) {
    builders[id](group);
    if (id === "wb") group.rotation.y = Math.PI;
    for (const part of group.children) part.userData.component = id;
}
