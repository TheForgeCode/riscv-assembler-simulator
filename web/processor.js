import * as THREE from './vendor/three/three.module.min.js';
import {components, routes} from './datapath.js';
import {buildComponent} from './components-3d.js';
import {analogies} from './analogies.js';

export function processor(host, {onSelect, hero = false} = {}) {
    const renderer = new THREE.WebGLRenderer({antialias: true, alpha: true});
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
    renderer.setClearColor(0x000000, 0);
    host.prepend(renderer.domElement);
    renderer.domElement.setAttribute('aria-hidden', 'true');
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 100);
    const board = new THREE.Group();
    scene.add(board, new THREE.HemisphereLight(0xfff4de, 0x61574a, 2.25));
    const light = new THREE.DirectionalLight(0xffeed2, 2.7);
    light.position.set(-4, 8, 4);
    scene.add(light);

    function box(parent, color, size, position, metalness = 0.2) {
        const mesh = new THREE.Mesh(new THREE.BoxGeometry(...size),
            new THREE.MeshStandardMaterial({color, metalness, roughness: 0.45}));
        mesh.position.set(...position);
        parent.add(mesh);
        return mesh;
    }

    box(board, 0x493f30, [9.64, 0.3, 6.42], [0, -0.33, 0], 0.08);
    box(board, 0x57634c, [9.44, 0.18, 6.22], [0, -0.105, 0], 0.08);
    for (const x of [-4.38, 4.38]) {
        for (const z of [-2.78, 2.78]) {
            const screw = new THREE.Mesh(new THREE.CylinderGeometry(.125, .125, .052, 16),
                new THREE.MeshStandardMaterial({color: 0xd0ae78, roughness: .6}));
            screw.position.set(x, .022, z);
            board.add(screw);
            box(board, 0x4d4232, [.15, .009, .026], [x, .053, z], .04);
        }
    }
    for (let pin = -9; pin <= 9; pin++) {
        box(board, 0xa9804e, [.18, .04, .32], [pin * .42, -.02, 2.99], .38);
    }

    const meshes = {};
    const segments = {};
    const labelLayer = document.createElement('div');
    labelLayer.className = 'scene-labels';
    host.append(labelLayer);
    const nameTag = document.createElement('span');
    nameTag.className = 'model-tag';
    nameTag.hidden = true;
    labelLayer.append(nameTag);
    const vector = new THREE.Vector3();
    const pickable = [];
    for (const [id, [, , , , x, y]] of Object.entries(components)) {
        const group = new THREE.Group();
        const home = new THREE.Vector3((x - 309) / 70, 0, (y - 204) / 64);
        group.position.copy(home);
        board.add(group);
        buildComponent(group, id);
        pickable.push(...group.children);
        meshes[id] = {group, home};
    }
    for (const [id, path] of Object.entries(routes)) {
        const tokens = path.match(/[MHV]|\d+/g);
        const points = [];
        let x = 0, z = 0;
        while (tokens.length) {
            const action = tokens.shift();
            if (action !== 'V') x = Number(tokens.shift());
            if (action !== 'H') z = Number(tokens.shift());
            points.push(new THREE.Vector3((x - 309) / 70, 0.09, (z - 204) / 64));
        }
        const curve = new THREE.CurvePath();
        for (let i = 1; i < points.length; i++) curve.add(new THREE.LineCurve3(points[i - 1], points[i]));
        const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints(points),
            new THREE.LineBasicMaterial({color: 0xba9b66}));
        const pulse = new THREE.Mesh(new THREE.SphereGeometry(0.095, 10, 8),
            new THREE.MeshBasicMaterial({color: 0xffcc70}));
        pulse.visible = false;
        board.add(line, pulse);
        const value = document.createElement('span');
        value.className = 'signal-value';
        value.hidden = true;
        labelLayer.append(value);
        segments[id] = {line, pulse, curve, value};
    }

    let yaw = -0.24, pitch = 1.03, distance = hero ? 17.7 : 17.2;
    let exploded = false, selected = null, hovered = null, active = [], payloads = {};
    let motion = true, labelsVisible = true, visible = true, width = 1, height = 1;
    let lastFrame = 0, time = 0, frame = 0, drag = null;
    const reduced = matchMedia('(prefers-reduced-motion: reduce)');
    const pointer = new THREE.Vector2();
    const ray = new THREE.Raycaster();

    function hit(event) {
        const rect = renderer.domElement.getBoundingClientRect();
        pointer.set((event.clientX - rect.left) / rect.width * 2 - 1,
            1 - (event.clientY - rect.top) / rect.height * 2);
        ray.setFromCamera(pointer, camera);
        return ray.intersectObjects(pickable)[0]?.object.userData.component;
    }

    function placeLabel(label, point) {
        point.project(camera);
        const halfLabel = label.offsetWidth / 2 + 4;
        const x = (point.x + 1) * width / 2;
        label.style.left = Math.max(halfLabel, Math.min(width - halfLabel, x)) + 'px';
        label.style.top = (1 - point.y) * height / 2 + 'px';
    }

    function liftHeight(id) {
        return {pc: .65, rom: 1.12, decode: .72, control: 1.07, reg: 1.2,
            imm: .48, alu: 1.46, ram: .87, wb: .48}[id];
    }

    function draw(now) {
        frame = 0;
        if (!visible) return;
        const elapsed = lastFrame ? Math.min((now - lastFrame) / 1000, 0.045) : 0;
        lastFrame = now;
        if (motion && !reduced.matches) time += elapsed;
        const angle = yaw + (hero && !drag && !reduced.matches ? Math.sin(time * 0.26) * 0.24 : 0);
        camera.position.set(Math.sin(angle) * Math.cos(pitch) * distance, Math.sin(pitch) * distance,
            Math.cos(angle) * Math.cos(pitch) * distance);
        camera.lookAt(0, 0, 0);
        camera.updateMatrixWorld();
        board.updateMatrixWorld();
        const activeNodes = new Set(active.flatMap(id => id.split('-')));
        const focus = hovered || selected;
        for (const [id, {group}] of Object.entries(meshes)) {
            const height = exploded ? liftHeight(id) : 0;
            group.position.y += (height - group.position.y) * (reduced.matches ? 1 : .16);
            for (const part of group.children) {
                part.material.emissive.set(focus === id || activeNodes.has(id) ? 0xf5a252 : 0x000000);
                part.material.emissiveIntensity = focus === id ? .34 : .2;
            }
        }
        const named = labelsVisible && focus;
        nameTag.hidden = !named;
        if (named) {
            const {home, group} = meshes[named];
            nameTag.textContent = components[named][0] + ' · ' + analogies[named].split(' · ')[0];
            vector.copy(home);
            vector.y = group.position.y + .71;
            placeLabel(nameTag, vector);
        }
        const visibleValue = active.find(id => payloads[id]);
        for (const [id, {line, pulse, curve, value}] of Object.entries(segments)) {
            const live = active.includes(id);
            line.material.color.set(live ? 0xffc361 : 0x9f885e);
            pulse.visible = live && motion && !reduced.matches;
            const progress = pulse.visible ? (time * 1.7) % 1 : 0.5;
            if (pulse.visible) pulse.position.copy(curve.getPoint(progress));
            value.hidden = Boolean(named) || id !== visibleValue;
            if (!value.hidden) {
                const position = curve.getPoint(progress);
                position.y += 0.45;
                placeLabel(value, position);
            }
        }
        renderer.render(scene, camera);
        const moving = Object.entries(meshes).some(([id, {group}]) => {
            const target = exploded ? liftHeight(id) : 0;
            return Math.abs(group.position.y - target) > 0.005;
        });
        if (moving || (!reduced.matches && motion && (hero || active.length))) invalidate();
    }

    function invalidate() {
        if (visible && !frame) frame = requestAnimationFrame(draw);
    }

    function resize() {
        const rect = host.getBoundingClientRect();
        width = Math.max(1, rect.width);
        height = Math.max(1, rect.height);
        camera.aspect = width / height;
        camera.fov = width / height < 1.22 ? 43 : 32;
        camera.updateProjectionMatrix();
        renderer.setSize(width, height, false);
        invalidate();
    }

    const observer = new IntersectionObserver(([entry]) => {
        visible = entry.isIntersecting;
        lastFrame = 0;
        invalidate();
    });
    observer.observe(host);
    new ResizeObserver(resize).observe(host);
    reduced.addEventListener('change', invalidate);
    renderer.domElement.addEventListener('pointerdown', event => {
        drag = {x: event.clientX, y: event.clientY, moved: false};
        renderer.domElement.setPointerCapture(event.pointerId);
    });
    renderer.domElement.addEventListener('pointermove', event => {
        if (!drag) {
            hovered = hit(event);
        } else {
            const dx = event.clientX - drag.x;
            const dy = event.clientY - drag.y;
            drag.moved ||= Math.abs(dx) + Math.abs(dy) > 2;
            yaw -= dx * 0.009;
            pitch = Math.min(1.5, Math.max(0.21, pitch + dy * 0.008));
            Object.assign(drag, {x: event.clientX, y: event.clientY});
        }
        invalidate();
    });
    renderer.domElement.addEventListener('pointerup', event => {
        if (drag && !drag.moved) {
            selected = hit(event);
            if (selected) onSelect?.(selected);
        }
        drag = null;
        invalidate();
    });
    renderer.domElement.addEventListener('pointercancel', () => { drag = null; });
    renderer.domElement.addEventListener('pointerleave', () => { hovered = null; invalidate(); });
    renderer.domElement.addEventListener('wheel', event => {
        if (!event.shiftKey && !event.ctrlKey) return;
        event.preventDefault();
        distance = Math.min(31, Math.max(10, distance + Math.sign(event.deltaY)));
        invalidate();
    }, {passive: false});
    resize();
    return {
        highlight(links, animate = true, values = {}) {
            active = links;
            motion = animate;
            payloads = values;
            for (const [id, segment] of Object.entries(segments)) segment.value.textContent = values[id] || '';
            invalidate();
        },
        select(id) { selected = id; invalidate(); },
        explode(value) { exploded = value; invalidate(); },
        labels(value) { labelsVisible = value; invalidate(); },
        reset() { yaw = -0.24; pitch = 1.03; distance = hero ? 17.7 : 17.2; invalidate(); },
        zoom(delta) { distance = Math.min(31, Math.max(10, distance + delta)); invalidate(); },
    };
}
