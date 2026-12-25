# Local-to-Databricks Development and Synchronisation Best Practices

Authoritative engineering guide for developing, testing, and synchronising code between a **local workstation** (VS
Code, Git, Windows + WSL2) and **Azure Databricks** (or Databricks Free Edition) in
[CagriCatik/databricks-brick-by-brick](https://github.com/CagriCatik/databricks-brick-by-brick) without manual file
uploads, duplicate code, or Git commit spam.

!!! tip "Core Principle"
    - Treat your local Git working tree as the **single source of truth**.
    - Run fast deterministic checks locally, stream interactive cloud execution from VS Code via **Declarative
      Automation Bundles (`databricks.yml`)** and **Databricks Connect**, and reserve Git commits for verified
      milestones.

**Jump to:** [Anti-Patterns vs Standards](#1-anti-patterns-versus-engineering-standards) ·
[Three-Loop Workflow](#2-the-three-loop-development-workflow) ·
[Thin Notebooks, Thick Modules](#3-code-architecture-thin-notebooks-thick-modules) ·
[Live Sync & Databricks Connect](#4-live-sync-and-remote-execution-from-vs-code) ·
[Windows + WSL2 Coexistence](#5-windows-and-wsl2-environment-isolation) ·
[Mechanism Matrix](#6-synchronisation-mechanism-comparison) ·
[Checklist](#7-operational-checklist)

---

## 1. Anti-Patterns versus Engineering Standards

When code must run both locally and on Databricks, friction almost always comes from using the wrong transport mechanism
for the current stage of development.

| Common Pain Point (Anti-Pattern) | Why It Fails | Docs-as-Code Engineering Standard |
| --- | --- | --- |
| **Manual browser upload / download** of `.py` or `.ipynb` files | Overwrites changes silently, bypasses code review, leaves no audit trail, and guarantees local/remote drift within hours. | Keep all notebooks in Git-friendly `# Databricks notebook source` (`.py`) format locally and sync automatically via `databricks bundle sync --watch` or the VS Code extension. |
| **Git "commit-push-pull ping-pong"** to test every two-line edit in a Databricks Git Folder | Turns a 2-second test into a 60-second ceremony and pollutes `git log` with dozens of `fix typo` / `try again` commits. | Use **Middle-Loop live sync** (`bundle sync --watch` or Databricks Connect) for uncommitted edits; commit to Git only when a logical step passes verification. |
| **Copy-pasting schemas, SQL views, or test fixtures** into every notebook | Bug fixes or schema changes must be edited in $N$ places; local `pytest` tests no longer test what the notebook actually runs. | **Thin Notebooks, Thick Modules:** define schemas, fixtures, and transformations once in Python packages (`src/` or `practice/lab/`) and import them from thin notebooks. |
| **Editing directly in the Databricks browser UI** while also editing in VS Code | Creates merge conflicts in Git Folders or orphaned uncommitted state inside `/Workspace/Users/...`. | Pick **one** active editor per session — preferably local VS Code synced one-way (`local → workspace`) into an isolated `.bundle/.../dev/files` sandbox. |
| **Sharing one `.venv` folder across Windows PowerShell and WSL2** | Windows (`Scripts/python.exe`) and Linux (`bin/python`) overwrite each other's virtual environment inside `/mnt/c/...`. | Keep the Windows `.venv` for Windows tools (Zensical, DuckDB) and redirect WSL2 via `UV_PROJECT_ENVIRONMENT="$HOME/.venvs/<project>"`. |

---

## 2. The Three-Loop Development Workflow

Separate daily engineering into **three feedback loops** ordered by latency and cost. Never pay cloud startup or sync
overhead for a mistake that a 100-millisecond local check can catch.

```mermaid
flowchart LR
    subgraph L1["1. Inner Loop (Local · < 1 s · Offline)"]
        E["Edit in VS Code"] --> T["Local DuckDB / pytest / Ruff / WSL PySpark"]
    end

    subgraph L2["2. Middle Loop (Live Cloud Dev · 1–3 s · No Git Commit)"]
        S["databricks bundle sync --watch\nor Databricks Connect v2"] --> W["Personal Dev Sandbox\n/Users/<you>/.bundle/<app>/dev/files"]
    end

    subgraph L3["3. Outer Loop (Milestone · Immutable Git & CI/CD)"]
        G["git commit & git push"] --> D["CI Checks + databricks bundle deploy\nor Git Folder Pull"]
    end

    L1 -- "Needs UC, Delta, Auto Loader,\nor Serverless verification" --> L2
    L2 -- "Feature / exercise verified" --> L3
```

!!! tip "Update your Databricks Git Folder from the terminal (zero browser clicks)"
    After `git push origin main`, you do not need to open the Databricks UI to click **Pull** on your Git Folder. Run one
    CLI command locally to fast-forward the workspace Git Folder immediately:

    ```bash
    databricks repos update /Users/<your-email>/databricks-brick-by-brick --branch main
    ```

### Which Loop Should Run Which Task?

| Task | Target Loop | Recommended Runtime | Sync Needed? |
| --- | --- | --- | --- |
| Pure Python logic, data contracts, schema checks | **Inner Loop** | Local Python + `pytest` (`LOCAL_PYTHON`) | None |
| ANSI SQL query logic, joins, window functions, reconciliation | **Inner Loop** | Local DuckDB runner (`LOCAL_SQL`) | None |
| PySpark DataFrame transformations, execution plans, RDD partitions | **Inner Loop** | Local PySpark on Linux / macOS / WSL2 (`LOCAL_SPARK`) | None |
| Running local PySpark scripts against cloud Unity Catalog tables | **Middle Loop** | **Databricks Connect v2** from VS Code to Serverless / Cluster | None (gRPC stream) |
| Interactive Databricks notebooks (`%sql`, `display()`, `dbutils`, Auto Loader) | **Middle Loop** | VS Code Databricks Extension / `databricks bundle sync --watch` | Automatic on ++ctrl+s++ |
| Completing a chapter, deploying Lakeflow Jobs/Pipelines, sharing with team | **Outer Loop** | `git push` + `databricks bundle deploy` (or Git Folder pull) | Git / Bundle deploy |

---

## 3. Code Architecture: "Thin Notebooks, Thick Modules"

To avoid maintaining two copies of your code ("one for local, one for Databricks"), split responsibilities cleanly:

```text
repository-root/
├── databricks.yml                  # Declarative Automation Bundle configuration
├── practice/
│   ├── lab/                        # THICK MODULES — Single Source of Truth
│   │   ├── fixture.py              # Deterministic data & schemas (imported everywhere)
│   │   ├── transformations.py      # Pure DataFrame functions: DataFrame -> DataFrame
│   │   └── tests/                  # Fast local pytest suite
│   └── 01-getting-started/
│       └── notebooks/              # THIN NOTEBOOKS — Interactive UI & %sql layer
│           ├── 00_setup_practice_data.py
│           ├── 01_set_up_sql.py
│           ├── 02_set_up_spark.py
│           └── 03_understand_the_data.py
```

### Rules for Portable Python + Notebook Repositories

1. **Store notebooks as `.py` source files (`# Databricks notebook source`), not `.ipynb` JSON:**
   - Diffs in `git diff` and Pull Requests stay clean, line-oriented, and free of base64 output blobs.
   - VS Code executes `# COMMAND ----------` cells natively via the Jupyter / Databricks Interactive Window (configured
     in `.vscode/settings.json`), while Databricks renders `# MAGIC %md` and `# MAGIC %sql` as native cells.
1. **Never hardcode `/Workspace/Users/<email>/...` inside notebooks:**
   - Both **Databricks Git Folders** and **Declarative Automation Bundles** synchronise the repository tree intact under
     a root folder (`.../files/`). Resolve the repository root dynamically relative to the current directory so imports
     work identically locally and in Databricks.
1. **Never call `spark.stop()` in code shared with Databricks:**
   - Locally, stopping a CLI session is fine (`if __name__ == "__main__":` in a local runner), whereas calling
     `spark.stop()` inside a Databricks notebook tears down the managed cluster/serverless session.
1. **Guard notebook-only globals (`spark`, `display`, `dbutils`):**
   - Provide lightweight fallbacks when running outside Databricks so the exact same `.py` notebook can be smoke-tested
     locally in CI or WSL PySpark:

```python
from pathlib import Path
import sys
from pyspark.sql import SparkSession

# 1. Obtain active Databricks session or create a local one
if "spark" not in globals():
    spark = SparkSession.builder.master("local[2]").appName("LocalCheck").getOrCreate()

# 2. Locate repository root automatically (works locally, in Bundle sync, and in Git Folders)
for candidate in (Path.cwd(), *Path.cwd().parents):
    if (candidate / "databricks.yml").exists() or (candidate / "practice" / "lab").exists():
        if str(candidate) not in sys.path:
            sys.path.insert(0, str(candidate))
        break

# 3. Import from the Single Source of Truth
from practice.lab.fixture import PAYMENTS, PAYMENT_SCHEMA
```

---

## 4. Live Sync and Remote Execution from VS Code

The repository root contains
[`databricks.yml`](https://github.com/CagriCatik/databricks-brick-by-brick/blob/main/databricks.yml), which unlocks
**Declarative Automation Bundles (DAB)** and the **Databricks Extension for VS Code**.

=== "Option A: Live File Mirroring (`bundle sync --watch`)"

    Use this when you want to edit locally in VS Code and click **Run** in the Databricks browser UI (for example to
    use `%sql` cells, `display()` charts, or Catalog Explorer side-by-side) **without** committing or uploading files:

    ```bash
    # 1. Authenticate once via OAuth (saves token securely outside the repository)
    databricks auth login --host https://<your-workspace-host> --profile dev

    # 2. Validate bundle configuration
    databricks bundle validate --target dev

    # 3. Start continuous one-way file sync (Local -> Databricks Dev Sandbox)
    databricks bundle sync --watch --target dev
    ```

    Every time you press ++ctrl+s++ in VS Code, the CLI pushes only the changed file within ~1 second to:

    ```text
    /Workspace/Users/<your-user>/.bundle/<bundle-name>/dev/files/
    ```

    !!! warning "Treat `.bundle/.../dev/files` as read-only in the browser"
        `.bundle/.../dev/files` is an **ephemeral personal deployment target**. Make all edits locally in VS Code so
        your Git working tree remains authoritative.

=== "Option B: Remote Execution in VS Code (`Databricks Connect v2`)"

    Use this when you do not want to leave VS Code at all:

    1. Install the official **Databricks** extension in VS Code (`databricks.databricks`).
    1. Open the repository root; the extension detects `databricks.yml` automatically.
    1. Sign in via OAuth and select **Serverless** (or an active cluster) under **Connect / Compute**.
    1. Enable **Databricks Connect**:
        - Running a `.py` file, a `# COMMAND ----------` cell, or `pytest` in VS Code executes your Python client
          locally while dispatching all `spark.*` DataFrame and SQL plans over gRPC to Databricks Serverless compute.
        - Zero file sync is required for pure DataFrame/SQL code because Spark Connect serialises the logical query
          plan directly.

---

## 5. Windows and WSL2 Environment Isolation

On a Windows workstation, three environments often touch the same repository checkout (`C:\Workspace\...` /
`/mnt/c/Workspace/...`). Keep their virtual environments strictly isolated so they never overwrite each other:

| Environment | Purpose | Virtual Environment Path | Command |
| --- | --- | --- | --- |
| **Windows PowerShell (repo root)** | Documentation site (`zensical serve`) | `<repo>\.venv` (Windows) | `.venv\Scripts\zensical.exe serve` |
| **Windows PowerShell (`practice/lab`)** | Fast local DuckDB SQL runner (`LOCAL_SQL`) | `<repo>\practice\lab\.venv` (Windows) | `uv run --project practice/lab ...` |
| **WSL2 Ubuntu (`practice/lab`)** | Local PySpark 4.x (`LOCAL_SPARK`) without Windows `winutils.exe` hacks | `$HOME/.venvs/practice` (native Linux filesystem) | `export UV_PROJECT_ENVIRONMENT="$HOME/.venvs/practice"` |

Persist the WSL2 isolation variables once inside Ubuntu (`~/.bashrc`) so opening a new WSL terminal can never clobber
your Windows `.venv`:

```bash
cat << 'EOF' >> ~/.bashrc
export UV_PROJECT_ENVIRONMENT="$HOME/.venvs/practice"
export SPARK_LOCAL_IP=127.0.0.1
EOF
source ~/.bashrc
```

!!! info "Performance bonus on WSL2 native ext4"
    Keeping `$HOME/.venvs/practice` on WSL2's native ext4 filesystem rather than `/mnt/c/` prevents Windows/Linux
    `.venv` collisions **and** makes Python imports and `uv sync` 5–10× faster than crossing the Windows/9P filesystem
    bridge.

---

## 6. Synchronisation Mechanism Comparison

| Mechanism | Direction | Sync Latency | Needs Git Commit? | Unity Catalog & Cloud Storage? | When to Use |
| --- | --- | --- | --- | --- | --- |
| **Local DuckDB / `pytest` / WSL PySpark** | Local only | **0 ms** | No | No (synthetic fixtures) | Fast daily iteration on SQL, Python, and Spark DataFrame logic |
| **Databricks Connect v2 (VS Code)** | Local code → Remote Spark (gRPC) | **0 ms** (plan streamed) | No | **Yes** | Running local `.py` scripts, cells, and integration tests against UC tables |
| **`databricks bundle sync --watch`** | Local files → `.bundle/.../dev/files` | **~1 s** on save | No | **Yes** | Interactive `%sql`, `display()`, `%run`, and notebook UI testing during active editing |
| **Databricks Git Folders** | Git remote ↔ `/Workspace/Users/...` | Manual `push` + `pull` | **Yes** | **Yes** | Clean milestone checkouts, code review, or working on a cloud-only laptop without VS Code |
| **`databricks bundle deploy`** | Local/CI → Workspace Jobs & Pipelines | **10–30 s** | Recommended (CI/CD) | **Yes** | Deploying Lakeflow Jobs, Declarative Pipelines, schemas, and production targets |
| **Manual Workspace File Import** | Browser upload | Manual | No | **Yes** | Quick one-off evaluation in Databricks Free Edition when CLI/Git is not configured yet |

---

## 7. Operational Checklist

- [ ] **Single editor per session:** Edit locally in VS Code; never make parallel edits inside `.bundle/.../dev/files`
      in the browser.
- [ ] **Single source of truth for logic and fixtures:** Put reusable schemas, datasets, and transformations in Python
      modules (`practice/lab/` or `src/`), not duplicated across notebooks.
- [ ] **Use `.py` (`# Databricks notebook source`) for versioned notebooks:** Avoid `.ipynb` output bloat in Git.
- [ ] **Isolate WSL2 virtual environments:** Always set `UV_PROJECT_ENVIRONMENT` to `$HOME/.venvs/...` inside WSL2.
- [ ] **Use Middle-Loop sync before committing:** Verify cloud-dependent changes via `databricks bundle sync --watch` or
      Databricks Connect first, then create one clean, atomic Git commit.
- [ ] **Never commit secrets or workspace tokens:** Keep credentials in `~/.databrickscfg` (managed via
      `databricks auth login`) and verify `.gitignore` excludes `.databrickscfg`, `.databricks/`, and `.env`.
