# Run, integrate and deploy

Run from the extracted `RVision` directory with Python 3.10 or later.

```bash
python3 main.py assemble examples/datapath.asm /tmp/rvision.bin
python3 main.py simulate /tmp/rvision.bin /tmp/rvision.trace --standard --stats
python3 -m unittest discover -s tests -v
python3 build_site.py
python3 -m http.server 8000 --directory build/site
```

On Fedora, open the local site with `xdg-open http://localhost:8000/`. Re-run `python3 build_site.py` after editing Python or web assets. In a fresh worktree, GitHub builds from clean inputs.

## Integrate with your existing repository

Adjust both paths to match your folders. Start with a clean checkout. Resolve any local changes before copying files, particularly existing workflow and documentation edits.

```bash
unzip ~/Downloads/RVision.zip -d ~/Downloads
cd ~/path/to/your/existing-riscv-repo
git status --short
git fetch origin
git switch main
git pull --ff-only origin main
git switch -c rvision-upgrade
rsync -avn --exclude=/.git/ ~/Downloads/RVision/ ./
rsync -av --exclude=/.git/ ~/Downloads/RVision/ ./
git status --short
git diff --check
git diff
python3 -m unittest discover -s tests -v
git add -- .github README.md CODE_GUIDE.md Assembler.py Simulator.py isa.py main.py debugger.py browser_bridge.py build_site.py docs examples tests web .gitignore .gitattributes
git diff --cached --stat
git diff --cached --check
git commit -m "Build RVision interactive RISC-V lab"
git push -u origin rvision-upgrade
```

Open a pull request to `main`, review it, then merge it. This keeps the repository's existing commit history. If a fast-forward pull fails, inspect the local and remote commits before integrating the branch.

## Enable GitHub Pages

1. In the GitHub repository, open **Settings → Pages**.
2. Set **Build and deployment → Source** to **GitHub Actions**.
3. Merge the changes to `main`. The workflow runs on pushes to `main`; you can also choose **Actions → Test and deploy RVision → Run workflow** on `main`.
4. Open the run and check its `build` and `deploy` jobs. Open the published URL from the deploy job. If you have GitHub CLI configured, run `gh run list --workflow deploy.yml`, then `gh run watch RUN_ID --exit-status`.

The configured public URL typically has the form `https://USERNAME.github.io/REPOSITORY/`. Verify by stepping the sample and confirming that a1 becomes 12. Add that verified URL to the README.

## Troubleshoot

| Symptom | Check |
|---|---|
| Build fails | Read the test output in the Actions run and reproduce locally with `python3 -m unittest discover -s tests -v`. |
| Pages setup or permission fails | Confirm the selected Pages source and permissions for the `github-pages` environment. The deployment job needs Pages write access and an OIDC token. |
| Entry loads but engine or examples return 404 | Confirm the uploaded root is `build/site`. Relative paths are required when serving from a repository subdirectory. |
| Runtime unavailable | Use HTTP rather than opening the HTML file directly. Confirm the worker, `web/vendor/pyodide` assets and staged `engine` files are present. |
| 3D unavailable | Verify the Three.js module loads and that the browser enables WebGL. The SVG datapath and component selector remain available. |
| Old assets | Check the deployed run refers to the expected commit, then reload with cache bypass. |

[Official GitHub Pages workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
