# Databricks CLI Cheat Sheet

Compact reference for daily work with the Databricks CLI. Command names and options were checked against the built-in help of **version 1.33.0**; they were not run against a workspace. The examples work with Azure Databricks and Databricks Free Edition unless stated otherwise.

!!! warning "Protect workspace credentials"
    Replace values in angle brackets, such as `<catalog>`. Never commit workspace hosts, tokens, or `~/.databrickscfg`
    to Git.

**Jump to:** [Setup](#setup-and-sign-in) · [Help and output](#help-output-and-profiles) · [Files](#files-and-volumes) · [Workspace](#notebooks-and-workspace-files) · [Unity Catalog](#unity-catalog) · [SQL](#sql-warehouses-and-queries) · [Jobs](#jobs) · [Pipelines](#pipelines) · [Bundles](#bundles) · [Secrets](#secrets) · [Free Edition](#free-edition) · [Problems](#common-problems)

## The Ten Most Useful Commands

| Task                              | Command                                                                |
| --------------------------------- | ---------------------------------------------------------------------- |
| Sign in                           | `databricks auth login --host https://<workspace-host> -p <profile>`   |
| Check who you are                 | `databricks current-user me`                                           |
| List catalogs                     | `databricks catalogs list`                                             |
| List files in a volume            | `databricks fs ls dbfs:/Volumes/<catalog>/<schema>/<volume>`           |
| Upload a file                     | `databricks fs cp data.csv dbfs:/Volumes/<catalog>/<schema>/<volume>/` |
| List jobs                         | `databricks jobs list`                                                 |
| Start a job                       | `databricks jobs run-now <job-id>`                                     |
| Check a bundle                    | `databricks bundle validate`                                           |
| Deploy a bundle                   | `databricks bundle deploy --target dev`                                |
| Run a job or pipeline in a bundle | `databricks bundle run <resource-key>`                                 |

## Setup and Sign-In

```bash
# Install on Windows, then restart the terminal
winget install Databricks.DatabricksCLI

# Check the version
databricks version

# Sign in through the browser (OAuth) and save the connection as a profile
databricks auth login --host https://<workspace-host> --profile free

# Test the connection
databricks current-user me --profile free
```

Use only the host, for example `https://dbc-a1b2c3d4-5e6f.cloud.databricks.com` or `https://adb-1234567890123456.7.azuredatabricks.net`. A URL copied from the browser can contain parameters such as an email address. The shell also interprets `&` and `?`, unless the URL is quoted.

| Task                                | Command                            |
| ----------------------------------- | ---------------------------------- |
| List saved profiles                 | `databricks auth profiles`         |
| Show which credentials the CLI uses | `databricks auth describe`         |
| Change the default profile          | `databricks auth switch`           |
| Remove a sign-in                    | `databricks auth logout <profile>` |

!!! danger "Token exposure"
    `databricks auth token` prints a live bearer access token to `stdout`. Never paste its output into chats, tickets,
    or notebooks.

## Help, Output and Profiles

```bash
databricks --help                  # all command groups
databricks jobs --help             # commands in one group
databricks jobs run-now --help     # arguments and options of one command
databricks jobs list --output json # machine-readable output
databricks jobs list --debug       # detailed log for troubleshooting
```

| Option            | Meaning                                   |
| ----------------- | ----------------------------------------- |
| `-p`, `--profile` | Select a saved connection                 |
| `-o`, `--output`  | `text` (default) or `json`                |
| `-t`, `--target`  | Select a bundle target                    |
| `--json`          | Pass a request body, best as `@file.json` |

To avoid typing the profile each time, set it for the current terminal:

=== "PowerShell"

    ```powershell
    $env:DATABRICKS_CONFIG_PROFILE = "free"
    ```

=== "Bash / WSL2 / macOS"

    ```bash
    export DATABRICKS_CONFIG_PROFILE=free
    ```

## Files and Volumes

Paths in volumes need the prefix `dbfs:`, even though the files are not in DBFS.

```bash
databricks fs ls dbfs:/Volumes/<catalog>/<schema>/<volume>
databricks fs mkdir dbfs:/Volumes/<catalog>/<schema>/<volume>/raw
databricks fs cp data.csv dbfs:/Volumes/<catalog>/<schema>/<volume>/raw/
databricks fs cp ./data dbfs:/Volumes/<catalog>/<schema>/<volume>/raw --recursive --overwrite
databricks fs cp dbfs:/Volumes/<catalog>/<schema>/<volume>/raw/data.csv ./download.csv
databricks fs cat dbfs:/Volumes/<catalog>/<schema>/<volume>/raw/data.csv
databricks fs rm dbfs:/Volumes/<catalog>/<schema>/<volume>/raw/data.csv
```

`fs rm --recursive` deletes a complete directory. List its contents first.

## Notebooks and Workspace Files

```bash
databricks workspace list /Workspace/Users/<user>
databricks workspace mkdirs /Workspace/Users/<user>/demo
databricks workspace import /Workspace/Users/<user>/demo/etl --file etl.py --language PYTHON --format SOURCE
databricks workspace export /Workspace/Users/<user>/demo/etl --file etl.py
databricks workspace import-dir ./notebooks /Workspace/Users/<user>/demo --overwrite
databricks workspace export-dir /Workspace/Users/<user>/demo ./backup
```

For a project with several files, prefer a [bundle](#bundles) or a Git folder.

## Unity Catalog

```bash
# Explore
databricks catalogs list
databricks schemas list <catalog>
databricks tables list <catalog> <schema>
databricks tables get <catalog>.<schema>.<table> --output json
databricks volumes list <catalog> <schema>

# Create a schema and a managed volume (note the different argument order)
databricks schemas create <schema> <catalog>
databricks volumes create <catalog> <schema> <volume> MANAGED

# Show and change permissions
databricks grants get table <catalog>.<schema>.<table>
databricks grants update table <catalog>.<schema>.<table> --json @grant.json
```

Content of `grant.json`:

```json
{
  "changes": [
    { "principal": "<user-or-group>", "add": ["SELECT"] }
  ]
}
```

## SQL Warehouses and Queries

```bash
databricks warehouses list
databricks warehouses start <warehouse-id>
databricks warehouses stop <warehouse-id>

# Run SQL through the Statement Execution API
databricks api post /api/2.0/sql/statements --json @query.json
```

Content of `query.json`:

```json
{
  "warehouse_id": "<warehouse-id>",
  "statement": "SELECT current_catalog(), current_user()",
  "wait_timeout": "30s"
}
```

A query starts a stopped warehouse automatically and therefore uses compute quota or causes costs.

## Jobs

```bash
databricks jobs list
databricks jobs get <job-id>
databricks jobs create --json @job.json
databricks jobs run-now <job-id>                       # waits for the result
databricks jobs run-now <job-id> --no-wait             # returns immediately
databricks jobs list-runs --job-id <job-id> --limit 5
databricks jobs get-run <run-id>
databricks jobs get-run-output <task-run-id>           # needs the run ID of a task
databricks jobs cancel-run <run-id>
databricks jobs repair-run <run-id> --rerun-all-failed-tasks
```

Content of `job.json` for a notebook on serverless compute; no cluster is specified:

```json
{
  "name": "demo-job",
  "tasks": [
    {
      "task_key": "etl",
      "notebook_task": { "notebook_path": "/Workspace/Users/<user>/demo/etl" }
    }
  ]
}
```

## Pipelines

```bash
databricks pipelines list-pipelines
databricks pipelines get <pipeline-id>
databricks pipelines start-update <pipeline-id> --validate-only
databricks pipelines start-update <pipeline-id> --wait
databricks pipelines stop <pipeline-id>
```

`--full-refresh` resets and recomputes all tables. Data that no longer exists in the source cannot be restored in this way.

## Bundles

Declarative Automation Bundles (formerly Databricks Asset Bundles) are the preferred way to manage jobs and pipelines as code.

```bash
databricks bundle init default-python       # create a project from a template
databricks bundle validate --target dev     # check the configuration
databricks bundle sync --watch --target dev # mirror local saves live to dev workspace
databricks bundle plan --target dev         # preview the changes
databricks bundle deploy --target dev       # create or update resources
databricks bundle run <resource-key> --target dev
databricks bundle summary --target dev      # list deployed resources with links
databricks bundle destroy --target dev      # delete deployed resources
```

Transfer an existing job into a bundle:

```bash
databricks bundle generate job --existing-job-id <job-id> --key my_job --bind
databricks bundle deploy --target dev
```

The usual order is **validate → plan → deploy → run**. `bundle destroy` asks for confirmation; do not combine it with `--auto-approve` for production.

## Secrets

```bash
databricks secrets create-scope <scope>
databricks secrets put-secret <scope> <key>    # prompts for the value
databricks secrets list-scopes
databricks secrets list-secrets <scope>        # shows names, not values
```

Enter the value at the prompt. With `--string-value`, it can remain in the shell history. In a notebook, read it with `dbutils.secrets.get("<scope>", "<key>")`.

## Compute (Azure Databricks)

These commands apply to classic compute, which Free Edition does not provide.

```bash
databricks clusters list
databricks clusters start <cluster-id>
databricks clusters delete <cluster-id>              # terminates the cluster
databricks clusters permanent-delete <cluster-id>    # removes it completely
```

## Free Edition

| Topic            | Effect on the CLI                                                                                   |
| ---------------- | --------------------------------------------------------------------------------------------------- |
| Compute          | Serverless only; do not specify `new_cluster` or `existing_cluster_id` in jobs                      |
| SQL warehouse    | One warehouse of size 2X-Small                                                                      |
| Jobs             | At most five concurrent job tasks per account                                                       |
| Pipelines        | One active pipeline per pipeline type                                                               |
| Account commands | `databricks account ...` cannot be used; there is no access to account-level APIs                   |
| Quota            | When it is exceeded, compute is unavailable for the rest of the day or, in extreme cases, the month |

The effects on the individual chapters are described in the [roadmap](ROADMAP.md#using-databricks-free-edition).

## Common Problems

| Symptom                                                           | Likely cause and solution                                                                     |
| ----------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| `cannot configure default credentials`                            | No matching profile: run `databricks auth login` or add `--profile`                           |
| Commands reach the wrong workspace                                | Run `databricks auth describe` and check the profile, environment variables and bundle target |
| Git Bash turns `/Workspace/...` or `/api/...` into a Windows path | Prefix the command with `MSYS_NO_PATHCONV=1` or use PowerShell                                |
| JSON errors on Windows                                            | Save the JSON in a file and use `--json @file.json` rather than escaping quotation marks      |
| `fs ls /Volumes/...` does not find the volume                     | Add the prefix: `dbfs:/Volumes/...`                                                           |
| `bundle` does not find a configuration                            | Change to the directory that contains `databricks.yml`                                        |
| `PERMISSION_DENIED`                                               | Check `USE CATALOG`, `USE SCHEMA` and the object privilege with `databricks grants get`       |

## Official References

- [Install or update the Databricks CLI](https://learn.microsoft.com/en-us/azure/databricks/dev-tools/cli/install)
- [Basic usage of the Databricks CLI](https://learn.microsoft.com/en-us/azure/databricks/dev-tools/cli/usage)
- [Databricks Free Edition limitations](https://docs.databricks.com/gcp/en/getting-started/free-edition-limitations)
- [Serverless compute limitations](https://learn.microsoft.com/en-us/azure/databricks/compute/serverless/limitations)
- Related chapters: [03 Azure Databricks Platform](03-azure-databricks-platform/README.md), [24 Lakeflow Jobs](24-lakeflow-jobs-and-orchestration/README.md) and [29 CI/CD and Deployment](29-cicd-and-deployment/README.md)
