from __future__ import annotations

import os
from dataclasses import replace
from pathlib import Path

from data_agent_baseline.config import AppConfig, DatasetConfig, RunConfig, load_app_config
from data_agent_baseline.run.runner import run_submission

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "configs" / "react_baseline.example.yaml"
DEFAULT_LOG_DIR = Path("/logs")


def _env_first(name: str, fallback: str = "") -> str:
    value = os.environ.get(name)
    if value is None:
        return fallback
    normalized = value.strip()
    if normalized:
        return normalized
    return fallback


def _write_log(log_dir: Path, message: str) -> None:
    log_dir.mkdir(parents=True, exist_ok=True)
    with (log_dir / "runtime.log").open("a", encoding="utf-8") as handle:
        handle.write(message.rstrip() + "\n")


def _load_submission_config() -> AppConfig:
    config_path = Path(os.environ.get("DABENCH_CONFIG", str(DEFAULT_CONFIG_PATH)))
    app_config = load_app_config(config_path)

    input_root = Path(_env_first("DABENCH_INPUT_DIR", "/input"))
    output_root = Path(_env_first("DABENCH_OUTPUT_DIR", "/output"))
    model_name = _env_first("MODEL_NAME", app_config.agent.model)
    api_base = _env_first("MODEL_API_URL", app_config.agent.api_base)
    api_key = _env_first("MODEL_API_KEY", app_config.agent.api_key)

    if not model_name:
        raise RuntimeError("Missing model name. Set MODEL_NAME or provide agent.model in the config.")
    if not api_base:
        raise RuntimeError("Missing model API URL. Set MODEL_API_URL or provide agent.api_base in the config.")

    return AppConfig(
        dataset=DatasetConfig(root_path=input_root),
        agent=replace(
            app_config.agent,
            model=model_name,
            api_base=api_base,
            api_key=api_key,
        ),
        run=RunConfig(
            output_dir=output_root,
            run_id=None,
            max_workers=1,
            task_timeout_seconds=app_config.run.task_timeout_seconds,
        ),
    )


def main() -> None:
    log_dir = Path(os.environ.get("DABENCH_LOG_DIR", str(DEFAULT_LOG_DIR)))
    try:
        config = _load_submission_config()
        _write_log(
            log_dir,
            f"Starting submission run with input={config.dataset.root_path} output={config.run.output_dir}",
        )
        artifacts = run_submission(config=config, output_root=config.run.output_dir)
        succeeded = sum(1 for item in artifacts if item.succeeded)
        failed = len(artifacts) - succeeded
        _write_log(
            log_dir,
            f"Completed submission run. tasks={len(artifacts)} succeeded={succeeded} failed={failed}",
        )
    except Exception as exc:
        _write_log(log_dir, f"Submission run failed: {exc}")
        raise


if __name__ == "__main__":
    main()
