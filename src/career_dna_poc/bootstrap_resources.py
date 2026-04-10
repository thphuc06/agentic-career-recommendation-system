from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess

from huggingface_hub import HfApi

from .config import EXTERNAL_DIR
from .fixtures import load_resource_manifest


def _safe_slug(value: str) -> str:
    return value.replace("/", "__").replace(":", "_")


def _json_safe(value: object) -> object:
    if hasattr(value, "to_dict"):
        return value.to_dict()
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_json_safe(item) for item in value]
    if isinstance(value, tuple):
        return [_json_safe(item) for item in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def _summarize_card_data(card_data: object) -> object:
    safe = _json_safe(card_data)
    if not isinstance(safe, dict):
        return safe
    summary = {}
    for key in ("language", "license", "size_categories", "task_categories", "tags", "pretty_name"):
        if key in safe:
            summary[key] = safe[key]
    dataset_info = safe.get("dataset_info")
    if isinstance(dataset_info, dict):
        summary["dataset_info"] = {
            "download_size": dataset_info.get("download_size"),
            "dataset_size": dataset_info.get("dataset_size"),
            "splits": dataset_info.get("splits"),
            "feature_names": [feature.get("name") for feature in dataset_info.get("features", []) if isinstance(feature, dict)],
        }
    return summary


def bootstrap_resources(metadata_only: bool = True) -> list[dict[str, object]]:
    EXTERNAL_DIR.mkdir(parents=True, exist_ok=True)
    api = HfApi()
    report: list[dict[str, object]] = []
    for resource in load_resource_manifest():
        if not resource.enabled:
            continue
        target_dir = EXTERNAL_DIR / _safe_slug(resource.id)
        target_dir.mkdir(parents=True, exist_ok=True)
        if resource.provider == "huggingface":
            info = api.dataset_info(resource.id) if resource.resource_type == "dataset" else api.model_info(resource.id)
            payload = {
                "provider": resource.provider,
                "resource_type": resource.resource_type,
                "id": resource.id,
                "sha": getattr(info, "sha", None),
                "siblings": [s.rfilename for s in getattr(info, "siblings", [])[:20]],
                "card_data": _summarize_card_data(getattr(info, "card_data", None)),
                "metadata_only": metadata_only,
            }
            (target_dir / "metadata.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
            report.append(payload)
            continue

        payload = {
            "provider": resource.provider,
            "resource_type": resource.resource_type,
            "id": resource.id,
            "metadata_only": metadata_only,
            "status": "skipped_no_credentials",
        }
        if os.getenv("KAGGLE_USERNAME") and os.getenv("KAGGLE_KEY"):
            command = [
                "kaggle",
                "datasets",
                "metadata",
                resource.id,
                "-p",
                str(target_dir),
            ]
            result = subprocess.run(command, capture_output=True, text=True, check=False)
            payload["status"] = "ok" if result.returncode == 0 else "failed"
            payload["stdout"] = result.stdout
            payload["stderr"] = result.stderr
        (target_dir / "metadata.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
        report.append(payload)
    return report
