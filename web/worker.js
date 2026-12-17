const runtime = new URL('./vendor/pyodide/', self.location);
importScripts(new URL('pyodide.js', runtime).href);

async function initialize() {
    const python = await loadPyodide({indexURL: runtime.href});
    for (const name of ['Assembler.py', 'Simulator.py', 'isa.py', 'browser_bridge.py']) {
        const response = await fetch('./engine/' + name);
        if (!response.ok) throw new Error('Could not load the Python module ' + name);
        python.FS.writeFile('/home/pyodide/' + name, await response.text());
    }
    python.runPython('import sys\nsys.path.insert(0, "/home/pyodide")\nfrom browser_bridge import dispatch');
    return python.globals.get('dispatch');
}

const dispatch = initialize();
dispatch.then(() => postMessage({ready: true}),
    error => postMessage({startupError: String(error.message)}));

self.onmessage = async ({data}) => {
    try {
        const call = await dispatch;
        postMessage({id: data.id, result: JSON.parse(call(JSON.stringify(data)))});
    } catch (error) {
        postMessage({id: data.id, error: String(error.message).trim().split('\n').at(-1)});
    }
};
