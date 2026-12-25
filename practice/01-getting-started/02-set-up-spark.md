# 02 — Set Up Spark

**Goal:** Start a local Spark session that already contains the practice data.
**Environment:** `LOCAL_SPARK` or `DATABRICKS_WORKSPACE`

You can start with the SQL tutorial and return to this step before Tutorial 03.

## Step 1: Switch to Linux, macOS or WSL

On Windows, do **not** run the Spark steps in PowerShell or Command Prompt — use WSL instead.

**Why WSL instead of native Windows?** Pure in-memory DataFrames can run on native Windows if a Windows JDK is
installed, **but** as soon as Spark writes Parquet, CSV, Delta Lake tables, or streaming checkpoints to disk it uses
Apache Hadoop's filesystem layer. On Windows, Hadoop requires native binaries (`winutils.exe` and `hadoop.dll` under
`HADOOP_HOME`) to emulate POSIX file permissions (`chmod`), and Apache does not ship official Windows builds of those
binaries with PySpark. Without unofficial third-party binaries, local writes fail with `HADOOP_HOME` or `NativeIO`
errors. Native Windows also differs in `C:\` URI handling and Python worker spawning (`spawn` instead of Linux `fork`),
whereas real Databricks clusters always run on Linux. WSL2 gives you a genuine Linux environment with zero workarounds.

From the repository root in PowerShell, enter WSL:

```powershell
wsl
```

This switches your terminal into your Linux shell in the same repository folder (under `/mnt/c/...`). Run **all**
remaining commands in this tutorial inside WSL (or directly in your terminal on Linux/macOS).

Check that Java 17 or 21 and `uv` are installed inside that Linux shell:

```bash
java -version
uv --version
```

If either tool is missing on Ubuntu, install it inside WSL:

```bash
sudo apt update && sudo apt install -y openjdk-21-jdk-headless
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Step 2: Install PySpark

```bash
export UV_PROJECT_ENVIRONMENT="$HOME/.venvs/practice"
export SPARK_LOCAL_IP=127.0.0.1
uv sync --project practice/lab --extra spark
```

The first line keeps the Linux environment outside the repository. Without it, WSL and Windows would overwrite each
other's `.venv`. Both `export` lines apply to the current terminal only, so repeat them in each new terminal or add them
to `~/.bashrc`.

## Step 3: Start the practice session

```bash
uv run --no-sync --project practice/lab python -i -m practice.lab.spark_session
```

During startup, Java and Spark print a few standard notices before `Ready: ...` and `>>>` appear:

- `WARNING: Using incubator modules: jdk.incubator.vector` — Spark 4 passes `--add-modules=jdk.incubator.vector` to the
  JVM so columnar readers (Parquet/Arrow) can use OpenJDK's SIMD Vector API. "Incubator" is an OpenJDK status (not
  Apache Incubator) meaning the JDK module's API is not yet permanently frozen, so Java always prints this reminder at
  startup. It is expected and harmless.
- `WARN NativeCodeLoader: Unable to load native-hadoop library...` — Spark uses its built-in Java implementations for
  compression/checksums instead of an optional C `libhadoop.so` library. Also normal for local development.

After some seconds, a Python prompt appears. These names are ready to use:

| Name | Content |
| --- | --- |
| `spark` | The Spark session |
| `payments`, `accounts`, `customer_history`, `ledger` | The source tables as DataFrames |
| `classified`, `accepted` | The checked payments, explained in the next step |
| `F`, `Window` | The usual PySpark imports |

Test it:

```python
payments.select("tx_id", "currency", "amount_cents").where("account_id = 'A'").orderBy("row_id")
```

Output:

```text
+-----+--------+------------+
|tx_id|currency|amount_cents|
+-----+--------+------------+
|T1   |EUR     |100         |
|T2   |EUR     |-40         |
|T1   |EUR     |100         |
|T6   |EUR     |300         |
+-----+--------+------------+
```

In the console, add `.show()` to see the rows. The tutorials print the final DataFrame of each block for you. SQL works
too, for example `spark.sql("SELECT COUNT(*) FROM payments").show()`. End the session with `spark.stop()` and `exit()`.

## Alternative: Databricks Notebook (Azure Databricks or Free Edition)

You can run all Spark DataFrame and Spark SQL lessons directly in a Databricks workspace without installing WSL, Java,
or `uv`:

1. Import [`notebooks/`](notebooks/README.md) via a Databricks Git folder, or upload
   [`notebooks/02_set_up_spark.py`](notebooks/02_set_up_spark.py) directly into your Workspace.
1. Attach **Serverless** (or Classic) compute and run the first setup cell. Because the notebook embeds the synthetic
   fixture directly and uses `CREATE OR REPLACE TEMP VIEW`, it needs no `sys.path` tweaking and no Unity Catalog schema
   privileges.
1. All local variables — `spark`, `payments`, `accounts`, `customer_history`, `ledger`, `classified`, `accepted`, `F`,
   and `Window` — are immediately ready. Use `.show()` for plain-text output matching the tutorials, or `display(df)`
   for Databricks' interactive table view. Do **not** call `spark.stop()` inside a Databricks notebook.
1. When creating new scratch notebooks in the same Databricks folder, run `%run ./00_setup_practice_data` in your first
   cell to preload all six DataFrames and temporary views.

Lessons in Tutorial 04 that inspect low-level RDD partitions (`df.rdd`), mutable Spark settings, or the classic Spark UI
behave differently on Serverless compute (Spark Connect) and require a Classic cluster. Those lessons point this out.

## If Something Goes Wrong

| Message | Cause | Fix |
| --- | --- | --- |
| `java` is not recognized (PowerShell error) | You are still in Windows PowerShell, not WSL | Run `wsl` first so your prompt switches to Linux, then repeat |
| `uv: command not found` | `uv` is installed on Windows, not inside WSL | Install `uv` inside WSL and restart the WSL shell (or run `source ~/.local/bin/env`) |
| `No module named 'pyspark'` (or `Removed virtual environment at: practice/lab/.venv`) | Step 2 was skipped or `UV_PROJECT_ENVIRONMENT` was not exported in this terminal | Export `UV_PROJECT_ENVIRONMENT="$HOME/.venvs/practice"` and `SPARK_LOCAL_IP=127.0.0.1`, run `uv sync --project practice/lab --extra spark`, then repeat Step 3 |
| `JAVA_GATEWAY_EXITED` | Java is missing or not found in WSL | Install Java 17 or 21 inside WSL and check `java -version` |
| `No module named 'practice'` | You are not in the repository root | Change to the root and repeat the command |
| `WARNING: Using incubator modules: jdk.incubator.vector` | OpenJDK notice that Spark enabled the JDK Vector API module | Normal on Java 17/21 — ignore it |
| Warnings about hostname (`WARN Utils`) or native Hadoop libraries (`WARN NativeCodeLoader`) | Loopback hostname resolution (if `SPARK_LOCAL_IP` is unset) or Java fallback for `libhadoop` | Export `SPARK_LOCAL_IP=127.0.0.1` for the hostname warning; ignore `NativeCodeLoader` |

Next: [Understand the data](03-understand-the-data.md)
