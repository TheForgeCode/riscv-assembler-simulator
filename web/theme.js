(() => {
    const key = 'rvision-theme';
    const options = ['system', 'light', 'dark'];
    const system = window.matchMedia('(prefers-color-scheme: dark)');
    let preference = 'system';

    try {
        const saved = localStorage.getItem(key);
        if (options.includes(saved)) preference = saved;
    } catch {
        // The switch also works for this page when browser storage is unavailable.
    }

    function applyTheme() {
        const theme = preference === 'system' ? (system.matches ? 'dark' : 'light') : preference;
        document.documentElement.dataset.theme = theme;
        const toolbarColor = document.querySelector('meta[name="theme-color"]');
        if (toolbarColor) toolbarColor.content = theme === 'dark' ? '#111110' : '#F7F6F2';
    }

    applyTheme();
    system.addEventListener('change', applyTheme);
    document.addEventListener('DOMContentLoaded', () => {
        const control = document.querySelector('#theme');
        control.value = preference;
        control.addEventListener('change', () => {
            preference = control.value;
            applyTheme();
            try { localStorage.setItem(key, preference); } catch { /* Page theme is already active. */ }
        });
    });
})();
