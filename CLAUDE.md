# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

FastHTML application managed with [uv](https://docs.astral.sh/uv/). Python 3.12+. Entry point is `main.py`, which calls `serve()` from `fasthtml.common` to run the app.

## Commands

- Run the app: `uv run main.py` (FastHTML's `serve()` starts the dev server)
- Add a dependency: `uv add <package>`
- Sync the environment from the lockfile: `uv sync`

There is no test suite or linter configured yet.

## Skills to use

- **`/uv`** — invoke for any Python dependency, environment, or script-running task. Do not fall back to `pip`, `venv`, or `python -m` directly; this project is uv-managed and `uv.lock` is the source of truth.
- **`/tigris-python-sdk`** — invoke whenever Tigris object storage enters scope (boto3 setup, presigned URLs, snapshots, bucket forking, conditional writes, the Bundle API, or the `tigris-boto3-ext` helpers).
- **`/conventional-commits`** — invoke for every commit. See below.

## Commits

Commits **must** follow the Conventional Commits spec and be created via the `/conventional-commits` skill (not ad-hoc `git commit` invocations). The skill handles the trailer format (`Assisted-by:` + `--signoff`) expected in this repo.
