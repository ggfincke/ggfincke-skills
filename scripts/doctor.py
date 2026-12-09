#!/usr/bin/env python3
# scripts/doctor.py
# inspect skill discovery and deployment drift without repairing them

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import always_on
import skill_deployment
import skill_inventory
import tooling_paths

ROOT = Path(__file__).resolve().parents[1]


def read_json_status(path: Path) -> tuple[dict, str]:
	try:
		if not path.is_file():
			return {}, "missing" if not path.exists() else "unreadable"
		value = json.loads(path.read_text(encoding="utf-8"))
		return (value, "ok") if isinstance(value, dict) else ({}, "malformed")
	except (OSError, ValueError):
		return {}, "unreadable_or_malformed"


def read_json(path: Path) -> dict:
	return read_json_status(path)[0]


def inspect_package(entry: Path, sources: Path) -> dict:
	source = sources / entry.name
	row = {"name": entry.name, "mode": "link" if entry.is_symlink() else "copy"}
	try:
		if not entry.is_dir() or not (entry / "SKILL.md").is_file():
			raise ValueError("package entrypoint unavailable")
		frontmatter = skill_inventory.parse_frontmatter_text(
			(entry / "SKILL.md").read_text(encoding="utf-8")
		)
		row["discovery_name"] = frontmatter.get("name") or None
		row["installed_digest"] = skill_deployment.package_digest(entry)
		row["source_digest"] = skill_deployment.package_digest(source) if source.is_dir() else None
		row["status"] = (
			"current"
			if row["installed_digest"] == row["source_digest"]
			else "drift"
			if source.is_dir()
			else "unrelated_or_retired"
		)
	except (OSError, ValueError, RuntimeError):
		row["status"] = "unreadable_or_unsafe"
	return row


# compare one recorded package w/ what is installed & w/ its source today
def _package_record_issues(root: Path, name: str, record: object) -> list[str]:
	if not name or Path(name).name != name or name in (".", ".."):
		return ["invalid recorded package name"]
	if not isinstance(record, dict) or record.get("mode") not in ("link", "copy"):
		return [f"{name}: invalid package record"]
	source = record.get("source")
	if not isinstance(source, str) or not Path(source).is_absolute():
		return [f"{name}: invalid source path"]
	issues = []
	try:
		entry = root / name
		if not entry.is_dir() or not (entry / "SKILL.md").is_file():
			raise ValueError("installed package unavailable")
		actual = skill_deployment.package_digest(entry)
		current_source = (
			skill_deployment.package_digest(Path(source)) if Path(source).is_dir() else None
		)
		mode = "link" if entry.is_symlink() else "copy"
		if actual != record.get("installed_digest") or current_source != record.get(
			"source_digest"
		):
			issues.append(f"{name}: content changed since deployment")
		if actual != current_source:
			issues.append(f"{name}: installed source drift")
		if mode != record["mode"]:
			issues.append(f"{name}: installation mode changed since deployment")
	except (OSError, ValueError, RuntimeError):
		issues.append(f"{name}: recorded package or source unavailable")
	return issues


# compare one recorded always-on region w/ the instruction file on disk
def _instruction_record_issues(record: object) -> list[str]:
	if (
		not isinstance(record, dict)
		or not isinstance(record.get("path"), str)
		or not Path(record["path"]).is_absolute()
		or not isinstance(record.get("agent"), str)
		or record["agent"] not in tooling_paths.AGENT_INSTRUCTION
		or not isinstance(record.get("region_digest"), str)
	):
		return ["invalid recorded instruction"]
	try:
		path = Path(record["path"])
		if not path.is_file():
			raise ValueError("instruction file unavailable")
		content = path.read_text(encoding="utf-8")
		match = always_on.REGION_RE.search(content)
		actual = hashlib.sha256((match.group() if match else "").encode()).hexdigest()
		if always_on.region_marker_error(content) or actual != record["region_digest"]:
			return [f"{record['agent']}: instruction drift"]
	except (OSError, ValueError, RuntimeError):
		return ["recorded instruction unavailable"]
	return []


# packages first, then instructions, so issue order matches the receipt's layout
def _lane_issues(root: Path, lane: dict) -> list[str]:
	issues = []
	packages = lane.get("packages")
	if not isinstance(packages, dict):
		issues.append("invalid recorded package collection")
		packages = {}
	for name, record in packages.items():
		issues.extend(_package_record_issues(root, name, record))
	instructions = lane.get("instructions")
	if not isinstance(instructions, list):
		return [*issues, "invalid recorded instruction collection"]
	for record in instructions:
		issues.extend(_instruction_record_issues(record))
	return issues


def receipt_issues(root: Path, generation: dict) -> list[str]:
	issues = []
	payload = {key: value for key, value in generation.items() if key != "generation"}
	digest = hashlib.sha256(
		json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
	).hexdigest()
	if digest != generation.get("generation"):
		issues.append("receipt content hash mismatch")
	lanes = generation.get("lanes")
	if not isinstance(lanes, dict) or generation.get("schema_version") != 1:
		return [*issues, "unsupported receipt schema"]
	for source_root, lane in lanes.items():
		if (
			not isinstance(source_root, str)
			or not Path(source_root).is_absolute()
			or not isinstance(lane, dict)
		):
			issues.append("invalid recorded deployment lane")
			continue
		issues.extend(_lane_issues(root, lane))
	return issues


def inspect_root(root: Path, sources: Path) -> dict:
	issues = []
	packages = []
	try:
		for entry in sorted(root.iterdir()) if root.is_dir() else []:
			if (entry / "SKILL.md").is_file() or entry.is_symlink():
				packages.append(inspect_package(entry, sources))
	except (OSError, RuntimeError):
		issues.append("installation root unreadable")
	receipt_path = root / skill_deployment.GENERATION_FILE
	generation, receipt_status = read_json_status(receipt_path)
	if receipt_path.is_symlink():
		issues.append("unsafe deployment receipt symlink")
	elif receipt_status == "ok":
		issues.extend(receipt_issues(root, generation))
	elif receipt_status != "missing":
		issues.append("deployment receipt unreadable or malformed")
	names: dict[str, list[str]] = {}
	for package in packages:
		name = package.get("discovery_name")
		if isinstance(name, str):
			names.setdefault(name, []).append(package["name"])
	return {
		"root": str(root),
		"exists": root.is_dir(),
		"packages": packages,
		"duplicate_names": {name: entries for name, entries in names.items() if len(entries) > 1},
		"generation": generation.get("generation"),
		"generation_status": "drift" if issues else "verified" if generation else "unrecorded",
		"generation_issues": issues,
	}


def inspect_instructions(agent: str) -> dict:
	path = tooling_paths.instruction_path(agent)
	try:
		if not path.is_file():
			raise OSError("instruction file unavailable")
		text = path.read_text(encoding="utf-8")
	except (OSError, ValueError, RuntimeError):
		return {"agent": agent, "path": str(path), "status": "missing"}
	match = always_on.REGION_RE.search(text)
	return {
		"agent": agent,
		"path": str(path),
		"status": "malformed"
		if always_on.region_marker_error(text)
		else "present"
		if match
		else "unmanaged",
		"region_digest": hashlib.sha256(match.group().encode()).hexdigest() if match else None,
	}


def main() -> int:
	parser = argparse.ArgumentParser(
		description="Inspect local skill installations and instruction files without changing them."
	)
	parser.add_argument("--target", action="append", choices=("agents", "claude", "agy"))
	parser.add_argument("--project", type=Path)
	parser.add_argument("--project-repo")
	parser.add_argument("--json", action="store_true")
	args = parser.parse_args()
	targets = args.target or ["agents", "claude", "agy"]
	sources = ROOT / "skills"
	if args.project:
		if args.project_repo:
			sources = ROOT / "projects" / args.project_repo
			if sources.resolve().parent != (ROOT / "projects").resolve():
				parser.error("--project-repo must name a direct projects/ child")
		roots = [
			(target, args.project / (".claude" if target == "claude" else ".agents") / "skills")
			for target in targets
		]
	else:
		if args.project_repo:
			parser.error("--project-repo requires --project")
		roots = [(target, tooling_paths.resolve_home(target) / "skills") for target in targets]
	installations = [{"target": target, **inspect_root(root, sources)} for target, root in roots]
	instruction_agents = (["codex"] if "agents" in targets else []) + targets
	instructions = (
		[]
		if args.project
		else [inspect_instructions(agent) for agent in dict.fromkeys(instruction_agents)]
	)
	legacy = tooling_paths.resolve_home("codex") / "skills"
	legacy_installation = inspect_root(legacy, sources)
	agents_names = {
		row.get("discovery_name")
		for installation in installations
		if installation["target"] == "agents"
		for row in installation["packages"]
	}
	legacy_names = sorted(
		{
			row["discovery_name"]
			for row in legacy_installation["packages"]
			if row.get("discovery_name") and row["discovery_name"] in agents_names
		}
	)
	report = {
		"schema_version": 1,
		"installations": installations,
		"instructions": instructions,
		"legacy_codex_duplicates": legacy_names,
	}
	print(json.dumps(report, indent=2 if not args.json else None))
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
