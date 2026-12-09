# tests/test_repository_doctor.py
# protect read-only diagnostics from malformed receipts and duplicate discovery names

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import support


doctor = support.load_module("repository_doctor", support.SCRIPTS_DIR / "doctor.py")


def write_package(root: Path, folder: str, name: str | None = None) -> Path:
	package = root / folder
	package.mkdir(parents=True)
	(package / "SKILL.md").write_text(
		f"---\nname: {name or folder}\ndescription: fixture\n---\n", encoding="utf-8"
	)
	return package


def write_receipt(root: Path, payload: dict) -> None:
	generation = hashlib.sha256(
		json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
	).hexdigest()
	(root / doctor.skill_deployment.GENERATION_FILE).write_text(
		json.dumps({**payload, "generation": generation}), encoding="utf-8"
	)


class RepositoryDoctorTests(unittest.TestCase):
	def test_receipts_validate_shapes_content_mode_and_discovery_names(self) -> None:
		with tempfile.TemporaryDirectory() as temporary:
			root = Path(temporary) / "installed"
			root.mkdir()
			sources = Path(temporary) / "sources"
			source = write_package(sources, "example")
			(root / "example").symlink_to(source, target_is_directory=True)
			digest = doctor.skill_deployment.package_digest(source)
			payload = {
				"schema_version": 1,
				"lanes": {
					str(sources): {
						"packages": {
							"example": {
								"source": str(source),
								"source_digest": digest,
								"installed_digest": digest,
								"mode": "link",
							}
						},
						"instructions": [],
					}
				},
			}
			write_receipt(root, payload)
			self.assertEqual(doctor.inspect_root(root, sources)["generation_status"], "verified")
			(source / "notes.txt").write_text("changed", encoding="utf-8")
			self.assertIn(
				"example: content changed since deployment",
				doctor.inspect_root(root, sources)["generation_issues"],
			)
			write_package(root, "duplicate-folder", "example")
			self.assertEqual(
				doctor.inspect_root(root, sources)["duplicate_names"],
				{"example": ["duplicate-folder", "example"]},
			)
			malformed_lanes = [
				None,
				[],
				{str(sources): None},
				{str(sources): {"packages": [], "instructions": []}},
				{str(sources): {"packages": {"example": None}, "instructions": []}},
				{str(sources): {"packages": {}, "instructions": [None]}},
				{str(sources): {"packages": {}, "instructions": [{"path": [], "agent": []}]}},
				{str(sources): {"packages": {"../escape": {}}, "instructions": {}}},
			]
			for lanes in malformed_lanes:
				with self.subTest(lanes=lanes):
					write_receipt(root, {"schema_version": 1, "lanes": lanes})
					report = doctor.inspect_root(root, sources)
					self.assertEqual(report["generation_status"], "drift")
					self.assertTrue(report["generation_issues"])
			(root / doctor.skill_deployment.GENERATION_FILE).write_text("{", encoding="utf-8")
			self.assertEqual(doctor.inspect_root(root, sources)["generation_status"], "drift")


if __name__ == "__main__":
	unittest.main()
