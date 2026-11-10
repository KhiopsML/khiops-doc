# Khiops Documentation Website

This is the technical repository for the Khiops documentation website.

## Local Development

### Setup

Install `uv` first (required for all commands below):

- Official installation instructions: https://docs.astral.sh/uv/getting-started/installation/

Building the site locally also requires the following tools. `local-build.sh`
checks for them and stops with an error if one is missing (`curl` is only
needed, and checked, when the Khiops Visualization version has to be resolved):

- `git`;
- `envsubst` (provided by `gettext`);
- `curl`, only to resolve the Khiops Visualization version when it is neither
  passed on the command line nor set in `environment.env`;
- `wget` and `unzip`, only with `--execute-tutorials`.

The script creates its own Python 3.14 virtual environment (`uv` downloads
Python if needed) and warns if the installed `uv` differs from the version
pinned in the CI workflow, so that local builds stay as close as possible to
the CI builds.

#### Windows

Two setups are possible: native Windows, running the scripts through Git Bash
from a Command Prompt (described first), or WSL, which provides a Linux
environment closest to the CI.

##### Native Windows (Command Prompt with Git Bash)

1. Install [Git for Windows](https://git-scm.com/download/win), which provides
   Git Bash, `git` and `curl`. The commands below assume that Git's `bash.exe`
   is `C:\Program Files\Git\bin\bash.exe`; adjust the path if Git is installed
   elsewhere.
2. Before cloning anything, configure Git globally (recommended):

   ```cmd
   git config --global core.autocrlf input
   git config --global core.longpaths true
   ```

   The shell scripts of this repository are always checked out with LF line
   endings (`.gitattributes`), and the build forces LF line endings and long-path
   support in its own clone of `khiops-python`, whose scripts (such as
   `create-doc`) would otherwise be checked out with CRLF line endings under the
   Windows default `core.autocrlf=true` and fail in Bash. The global settings
   still matter for the clone of this repository itself and for repositories
   that `khiops-python`'s `create-doc` clones during the build (such as the
   tutorial repository), which follow your Git configuration. If you already
   cloned this repository with the default `core.autocrlf=true`, its shell
   scripts are still correct.
3. Clone this repository in a short path (for example `C:\dev\khiops-doc`):
   the build generates deeply nested files and Windows limits path lengths.
4. Install `uv` (see the Setup instructions above). Open a new Command Prompt
   after installing `uv`, so that the updated `PATH` is taken into account.
5. Check that the required tools are available to Git Bash:

   ```cmd
   "C:\Program Files\Git\bin\bash.exe" -c "command -v git curl envsubst uv"
   "C:\Program Files\Git\bin\bash.exe" -c "command -v wget unzip"
   ```

   Each command prints the location of every tool it finds; a tool that is not
   printed is missing. `wget` and `unzip` are only needed with
   `--execute-tutorials`.

   Git Bash does not provide `wget` or `unzip`, and may not provide `envsubst`.
   Install the missing ones with a Windows package manager and make sure they
   are on the Windows `PATH`, which Git Bash inherits. For example, with
   [Scoop](https://scoop.sh/):

   ```cmd
   scoop install wget unzip gettext
   ```

6. Run the build from a Command Prompt at the repository root, calling Git Bash
   explicitly:

   ```cmd
   "C:\Program Files\Git\bin\bash.exe" ./local-build.sh
   ```

   In PowerShell, prefix that command with `&`. Do not use a bare `bash`
   command: it may launch WSL instead of Git Bash; use `where bash` in Command
   Prompt to check. Every `./local-build.sh ...` command in the next section
   is run the same way on native Windows, with the same prefix and the same options.

Windows-specific notes:

- With `--local-khiops-python DIR`, give the path with forward slashes
  (`C:/dev/khiops-python`), or quote it if it contains spaces.
- Stop `--serve` with Ctrl+C. If the terminal does not respond, close it and
  delete the `.venv-local-build` directory manually. Deleting that directory can
  also fail temporarily if an antivirus or indexer locks its files; running the
  script again recreates it.

##### WSL

WSL runs the build in a Linux environment, like the CI. It needs its own Linux
installation of `uv` and of the build dependencies; it does not use the Windows
`uv.exe` installation. For example, on Ubuntu:

```bash
sudo apt-get install git curl gettext-base wget unzip
```

Clone this repository inside the WSL file system (for example under `~/`),
not under `/mnt/c`: the Windows drive is much slower and can introduce CRLF
line endings. The server started by `--serve` can be opened from the Windows
browser at the indicated `http://127.0.0.1:8000/` URL.

#### Python development environment (optional)

This step is not needed to run `local-build.sh`, which creates its own virtual
environment. It is only needed to edit the tutorial notebooks, to use
`pre-commit`, or to run `uv run …` commands directly. Once the repository is
cloned (on native Windows, from a Command Prompt at the repository root), run:

```bash
uv sync --frozen --extra notebooks --extra pythonapi --extra dev
```

### Run

The Python API pages (`docs/api-docs/python-api/`) are generated from the `khiops-python` source (not fetched as prebuilt HTML). Run:

```bash
./local-build.sh
```

On native Windows, run this and every other `./local-build.sh ...` command of this
section from a Command Prompt as
`"C:\Program Files\Git\bin\bash.exe" ./local-build.sh ...` (see Setup).

The versions used by the build are read from `environment.env`, the same file
that drives the CI. To build another version, edit that file (it is the only
file you should need to edit before a build), or override any value on the
command line; command-line options take precedence over `environment.env`:

```bash
./local-build.sh --khiops-version VERSION --khiops-python-version PYVERSION --khiops-samples-version SAMPLESVERSION
```

Unlike the CI, which runs on a reviewed repository state, the script cannot
assume that `environment.env` is correct. It therefore stops with an error if a
mandatory version is neither passed on the command line nor defined in
`environment.env`: the Khiops core, Khiops Python and `khiops-samples`
versions, and the GCS, S3 and Azure driver versions. The remaining values have
defaults:

- the `khiops-python` Git ref (`KHIOPS_PYTHON_REF`) defaults to the Khiops
  Python version;
- the `khiops-python-tutorial` Git ref (`KHIOPS_PYTHON_TUTORIAL_VERSION` in
  `environment.env`) defaults to `main`;
- the Khiops Visualization version (`KHIOPS_VIZ_VERSION`) defaults to the
  latest GitHub release of
  [KhiopsML/khiops-visualization-desktop](https://github.com/KhiopsML/khiops-visualization-desktop/releases/latest),
  as in the CI. This is the only version resolved from the network; the build
  itself still needs network access to install packages and to clone
  `khiops-python` (which can also be cloned from a local repository).

Values already exported in your shell are ignored. Only `environment.env` and the
command line are used.

A `khiops-samples` release passed on the command line that differs from the one
in `environment.env` may not be compatible with older tutorials or Python
versions.

Core and Python release versions can differ. The Python source ref must also
support Zensical: it needs `doc/util/create-doc` and `zensical.toml`. The Python
release tag `11.0.1.0` still uses Sphinx and cannot be built by this pipeline.
The build reports an error for incompatible refs rather than silently using
another ref. For a local preview using the newer documentation sources on `main`,
pass the ref explicitly (or uncomment `KHIOPS_PYTHON_REF=main` in
`environment.env`):

- on native Windows:

  ```cmd
  "C:\Program Files\Git\bin\bash.exe" ./local-build.sh --khiops-python-ref main
  ```

- on Linux, macOS and WSL:

  ```bash
  ./local-build.sh --khiops-python-ref main
  ```

This documents and installs the Python sources from `main`, not the exact
release; `--khiops-python-version` (or its value in `environment.env`) only sets
the displayed version when a separate ref is supplied. For release-accurate
documentation, use a compatible Zensical-based release ref and its matching
version instead.

Unless `--khiops-python-ref REF` (or `KHIOPS_PYTHON_REF`) is specified,
`PYVERSION` is also used as the `khiops-python` Git ref, so it must be an
existing, compatible Git ref. You can list the available release tags with
`git ls-remote --tags https://github.com/KhiopsML/khiops-python.git`.

This installs the selected Khiops core version via Uv, clones `khiops-python`
(checked out at the selected ref, by default the tag matching the Khiops Python
version), converts its docstrings into the `docs/api-docs/python-api/` tree,
regenerates the Python API nav, and builds the whole site with Zensical into
`./site`. The script uses a separate `.venv-local-build` environment, which is
removed automatically when it exits; your normal `.venv` is left untouched.

During the build, `zensical.toml` is temporarily modified (versions and Python
API navigation), `docs/api-docs/python-api.md` is removed, and generated files
are created under `docs/api-docs/python-api/` and `docs/tutorials/notebooks/`.
All of this is restored or removed when the build ends, therefore do not edit
these files while a build is running.

Use `--local-khiops-python DIR` to clone a local `khiops-python` Git repository
instead of the GitHub one. Commits that have not been pushed can be used, but
uncommitted changes are not included. The ref (tag, branch or commit) is looked
up in that local repository, so pass `--khiops-python-ref` when the default tag
does not exist there.

Useful flags (see `./local-build.sh --help` for the full list). Unless stated
otherwise, the default is the value read from `environment.env`:

- `--khiops-version VER` - Khiops core version to install via Uv
- `--local-khiops-python DIR` - build from a local `khiops-python` Git repository
- `--khiops-python-version VER` - Khiops Python version to document in the built site
- `--khiops-python-ref REF` - `khiops-python` Git ref (tag, branch or commit) to build from, in the GitHub or the local repository (default: `KHIOPS_PYTHON_REF` in `environment.env`, otherwise the Khiops Python version)
- `--kni-tutorial-ref REF` - KNI tutorial Git ref (default: same value as `khiops-version`)
- `--local-kni-tutorial DIR` - use a local KNI tutorial checkout as-is; the remote and ref options are ignored
- `--kni-tutorial-repo URL` - KNI tutorial repository to clone (default: `KhiopsML/KNI-tutorial`)
- `--khiops-samples-version VER` - published `khiops-samples` release used by the tutorials and by the `khiops-python` documentation build; branch names such as `11.0.0` are not release archives
- `--khiops-python-tutorial-ref REF` - `khiops-python-tutorial` Git ref (default: `KHIOPS_PYTHON_TUTORIAL_VERSION` in `environment.env`, otherwise `main`)
- `--khiops-viz-version VER` - Khiops Visualization version (default: `KHIOPS_VIZ_VERSION` in `environment.env`, otherwise the latest GitHub release)
- `--khiops-gcs-driver-version VER`, `--khiops-s3-driver-version VER`, `--khiops-azure-driver-version VER` - driver versions displayed/linked on the site
- `--execute-tutorials` - also execute khiops-doc's own tutorial notebooks (`docs/tutorials/sourced-notebooks/`)
- `--serve` - after the build, serve the built `./site` on http://127.0.0.1:8000/ (no live reload; rebuild to see changes). Stop it with Ctrl+C.

After Zensical builds the site, the shared pipeline checks out the requested
KNI tutorial version (or uses the local checkout) and copies its regular files
unchanged to `site/tutorials/kni-tutorial/`, excluding hidden files and
directories. The cloned checkout is removed after copying; a local checkout
is left untouched. The README, Python reference, sources and data remain static
resources: no KNI tutorial HTML pages, search entries or sitemap entries are
generated. The editorial introduction to `llms.txt` links to the README,
Python reference and example files.

To preview an already built site without rebuilding, serve the output directory directly:

```bash
python -m http.server --bind 127.0.0.1 --directory site
```

On Windows, use `py -m http.server --bind 127.0.0.1 --directory site` if
`python` is not on your `PATH`.

Then open in a web browser the indicated URL, usually http://127.0.0.1:8000/.
After rebuilding the site, force-refresh the page (Ctrl+F5 on Windows/Linux or
Cmd+Shift+R on macOS) if the browser still shows the previous version.

### LLM-Friendly Markdown

Zensical generates `site/llms.txt` and Markdown exports for the selected pages
as part of the normal build. Maintain the editorial introduction in
`[plugins.llmstxt].markdown_description` in `zensical.toml`; ordered sections,
page selectors, and descriptions live in `[plugins.llmstxt.sections]`. Selectors
are relative to the documentation source directory. Intentional exclusions are
listed alongside them in `[extra.llmstxt].excluded_sources`; update that list
when the selected source set changes. The plugin's `full_output` option is
intentionally unset, so the build does not publish `llms-full.txt`.

The index groups pages by their main topic; former nested categories are
flattened into these sections. Links to the static KNI files and external
repositories are maintained in `markdown_description` because they are not
Zensical pages. The plugin places these sections before the generated sections.

Page Markdown is emitted beside its HTML route, not under a separate
`/markdown/` prefix. For example, the generated
`site/api-docs/python-api/core/api/index.html` page has a corresponding
`site/api-docs/python-api/core/api/index.md` export, while `site/llms.txt` is
published at `/llms.txt`.

Python docstring sections use the `list` presentation. This intentionally
changes parameter and return layouts in both HTML and Markdown while keeping
the existing HTML routes and documented content.

The exports are intended for online use. Links and fragments are left as
Zensical generates them; links inside a Markdown page can point to HTML pages,
and fragment handling depends on the client. Offline navigation and
Markdown-only links are not guaranteed.

The shared build validates the index without modifying it or the page exports.
It checks selected and excluded source coverage, selected exports and local
index destinations, including indexed KNI resources. A missing local index
target fails the build with its destination; external URLs and links or
fragments inside exported pages are not checked by this validator. When a new
Markdown source is reported as unclassified, update `zensical.toml`: add its
path or a matching selector to a section under `[plugins.llmstxt.sections]`,
or intentionally exclude it under `[extra.llmstxt].excluded_sources`.
Do not edit the generated `site/llms.txt` directly. Update selectors and
exclusions together when the intended export set changes.

### Editing Tutorial Notebooks

- Edit source notebooks in `docs/tutorials/sourced-notebooks/` (`.ipynb` files).
- Generated Markdown pages are written to `docs/tutorials/notebooks/` by the converter (a local build removes this directory when it ends).
- After changing a source notebook, regenerate pages with the following command
  (this requires the Python development environment described in Setup):

```bash
uv run python scripts/convert_notebooks.py
```

### Editing Discussion Topics

The Q&A pages are generated from [Khiops Discussions](https://github.com/orgs/KhiopsML/discussions).
Edit the source discussion and its labels rather than editing the generated pages.

- Add exactly one label whose name starts with `Topic/`, such as `Topic/Deployment`.
  The label's description becomes the topic heading. Discussions without a
  `Topic/` label are not published; discussions with multiple topic labels or
  an empty label description are reported for correction.
- For a ready-to-use discussion, its title and initial post become the question
  and answer. For a user discussion, add a `### Question summary` section to
  the first reply. Its text becomes the question and the rest of the reply
  becomes the answer.
- Attached images and scripts may each be at most 100,000 bytes. A discussion
  with an oversized file is omitted and reported; scripts are never executed.
- Imported image and Python script filenames include the discussion number,
  preceding subsection title, and a number (for example `993-experiments-1.png`
  and `993-experiments-1.py`). They can change when headings or attachment
  order change.
- Specify a language on fenced code blocks (for example `python` or `kdic`)
  to enable syntax highlighting on the site.
- Write answers in Markdown: supported formatting is kept in the generated
  pages and rendered using the site's styles. Raw HTML is sanitized during
  import.
- Write math using `$...$` for inline formulas, or `$$...$$` or a `math`
  fenced block for display formulas.
- Plain web addresses in discussion text are made clickable during import.

The discussion synchronization workflow runs weekly and can also be started
manually:

1. Open [Synchronize discussions in GitHub Actions](https://github.com/KhiopsML/khiops-doc/actions/workflows/sync-discussions.yml).
2. Click **Run workflow**, select the default branch, and click **Run workflow**
   to confirm.

Manual runs do not require the weekly schedule to be enabled.
After the first manual run has verified access to the source discussions and
pull-request creation, enable the weekly schedule by setting the repository
Actions variable `DISCUSSION_SYNC_SCHEDULE_ENABLED` to `true`. It proposes
generated file additions, updates and removals in a pull request, along with
discussions without a topic label and invalid discussions. Review the pull
request before merging. An unchanged oversized-file
warning that was already merged is repeated in the workflow summary rather
than creating another identical pull request.

To preview the proposed changes before merging, check out the synchronization
pull request's branch and run `./local-build.sh --serve`. See
[Local Development](#local-development) for prerequisites and Windows instructions.

Alternatively, run the **Website** workflow manually on the pull request's
branch with `deploy-gh-pages` disabled. Download and extract its `khiops-doc`
artifact, then serve the extracted site directory and open
http://127.0.0.1:8000/:

```bash
python -m http.server --bind 127.0.0.1 --directory PATH
```

Replace `PATH` with the extracted site directory. The synchronization workflow
itself does not build a site artifact.

#### Generating discussion pages locally

To generate the changes locally instead, authenticate `gh` with access to
`KhiopsML/khiops` and run from the repository root:

```bash
uv run --frozen python -m python.discussions.generate_discussions --report /tmp/discussion-report.md
```

Review the report and generated changes, preview them with
`./local-build.sh --serve`, then submit the changes in a pull request.
See [discussion synchronization](python/discussions/README.md#workflow) and
[Local Development](#local-development) for details, prerequisites and Windows
instructions.

### pre-commit

The Python development environment described in Setup (`uv sync`) installs the
`pre-commit` tool. This allows to automatize some tasks such as formatting and cleaning of the notebooks. To use it, it is necessary to install it locally:

```bash
uv run pre-commit install
```

The configured tasks will run every time you make a commit. You may also run them at any time with the line

```bash
uv run pre-commit run --verbose --all-files
```

### Highlighting Khiops Dictionary Code

The Khiops Dictionary Language code can be highlighted by using the `kdic` syntax in code blocks:

```kdic
Dictionary Example
{
  Categorical target;
  Numerical feature;
};
```

The rule signatures can be highlighted with the `kdic-api-docs` syntax:

```kdic-api-docs
Numerical Diff(Numerical value1, Numerical value2);
```

## Production

### Basics

The CI/CD workflow (`.github/workflows/ci.yml`) installs Khiops core (via Uv)
and then runs the same build pipeline as `local-build.sh`: it clones
`khiops-python` (at the Git tag given by `KHIOPS_PYTHON_VERSION` by default in
the CI, unless overridden via the `KHIOPS_PYTHON_REF` variable in
`environment.env`), prepares its Zensical-based API doc sources via `create-doc
-p` (see `.github/scripts/prepare-python-api-doc.sh`), copies them into
`docs/api-docs/python-api/`, regenerates the Python API nav, and builds the
resulting site with Zensical. This shared pipeline lives in
`.github/scripts/build-doc.sh`, used by both the CI workflow and
`local-build.sh` - there is no separate `build-doc` composite action. Both read
the versions from `environment.env`, so a local build with no command-line
option uses the same versions as the CI.

Only a single version of the site is built and deployed.

### CI/CD Usage

The CI/CD can only be launched manually, from the GitHub interface. A pull request is not necessary to this end and has no effect on the CI/CD execution.

The CI/CD supports the following `workflow_dispatch` inputs, all with sensible defaults:

- `execute-khiops-tutorials` (boolean, default `false`) - also execute khiops-doc's own tutorial notebooks
- `deploy-gh-pages` (boolean, default `false`) - deploy the built site to GH Pages
- `check-links` (boolean, default `false`) - check the built site for broken links

By default, the CI only builds the documentation and uploads it as a GitHub workflow artifact, without deploying it to GitHub Pages.

### Local Inspection of the Khiops Website

The artifact created by the CI/CD at the build stage allows for manual, local inspection of the documentation build.

To do this, unzip the artifact into a directory, then, within that directory, launch an HTTP server, via, for example:

```bash
python -m http.server --bind 127.0.0.1
```

On Windows, use `py -m http.server --bind 127.0.0.1` if `python` is not on your
`PATH`.

Then open in a web browser the following URL: http://127.0.0.1:8000/.

You don't need to restart the server every time but you need to refresh the pages when you modify files.

### Deploy to khiops.org

To deploy the web site to khiops.org, launch the "Website" workflow manually: go to the "Actions" tab, run the workflow on the `dev` branch, and set the `deploy-gh-pages` input to `true`.
