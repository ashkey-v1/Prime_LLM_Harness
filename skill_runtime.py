"""Small, read-only runtime for PRIME's progressive skill library."""
from __future__ import annotations
from pathlib import Path
import re

MAX_SKILL_FILE_BYTES = 1_000_000
TEXT_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".py", ".js", ".ts", ".tsx", ".jsx", ".css", ".html", ".svg", ".xml", ".sh", ".ps1"}

SKILL_TOOL = {
    "type": "function",
    "function": {
        "name": "skill",
        "description": "Navigate PRIME's skill library. Load a skill's complete SKILL.md map, then read a mapped file or list a mapped directory only when needed.",
        "parameters": {
            "type": "object",
            "properties": {
                "operation": {"type": "string", "enum": ["load", "read"]},
                "skill_id": {"type": "string", "description": "Exact skill ID from the startup catalogue."},
                "path": {"type": "string", "description": "Skill-relative file or directory path for read. Omit or use '.' to list the skill root."}
            },
            "required": ["operation", "skill_id"],
            "additionalProperties": False
        }
    }
}

class SkillRuntime:
    """Read-only, path-confined skill loader."""
    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self.index_path = self.root / "INDEX.md"
        if not self.root.is_dir() or not self.index_path.is_file():
            raise FileNotFoundError(f"Skill library or INDEX.md missing: {self.root}")
        self.skills = self._read_catalogue()

    def _read_catalogue(self) -> dict[str, str]:
        text = self.index_path.read_text(encoding="utf-8")
        skills = {}
        for match in re.finditer(r"^### ([a-z0-9][a-z0-9-]*)\s*\n- \*\*Purpose:\*\* (.+)", text, re.M):
            skills[match.group(1)] = match.group(2).strip()
        if not skills:
            raise ValueError("INDEX.md contains no valid skill entries.")
        return skills

    def catalogue_text(self) -> str:
        return "\n".join(f"- {key}: {value}" for key, value in self.skills.items())

    def execute(self, arguments: dict) -> dict:
        if not isinstance(arguments, dict):
            raise ValueError("Skill arguments must be an object.")
        operation, skill_id = arguments.get("operation"), arguments.get("skill_id")
        if operation not in {"load", "read"}:
            raise ValueError("operation must be load or read.")
        if not isinstance(skill_id, str) or skill_id not in self.skills:
            raise ValueError(f"Unknown skill ID: {skill_id!r}")
        base = self._resolve(skill_id, ".")
        if operation == "load":
            target = self._resolve(skill_id, "SKILL.md")
            return {"ok": True, "operation": "load", "skill_id": skill_id,
                    "path": f"{skill_id}/SKILL.md", "content": self._read_file(target)}
        relative = arguments.get("path", ".")
        if not isinstance(relative, str) or not relative.strip():
            raise ValueError("path must be a non-empty relative path.")
        target = self._resolve(skill_id, relative)
        if target.is_dir():
            entries = sorted(
                ({"name": p.name, "type": "directory" if p.is_dir() else "file"}
                 for p in target.iterdir() if not p.name.startswith(".")),
                key=lambda item: (item["type"] != "directory", item["name"].lower()))
            return {"ok": True, "operation": "read", "skill_id": skill_id,
                    "path": str(target.relative_to(base)).replace("\\", "/") or ".",
                    "entries": entries}
        if not target.is_file():
            raise FileNotFoundError(f"Skill resource not found: {relative}")
        if target.suffix.lower() not in TEXT_SUFFIXES:
            raise ValueError(f"Unsupported text resource type: {target.suffix}")
        return {"ok": True, "operation": "read", "skill_id": skill_id,
                "path": str(target.relative_to(base)).replace("\\", "/"),
                "content": self._read_file(target)}

    def _resolve(self, skill_id: str, relative: str) -> Path:
        base = (self.root / skill_id).resolve()
        if base.parent != self.root or not base.is_dir():
            raise ValueError("Invalid skill directory.")
        candidate = (base / relative).resolve()
        if candidate != base and base not in candidate.parents:
            raise ValueError("Skill path escapes its skill directory.")
        if not candidate.exists():
            raise FileNotFoundError(f"Skill path not found: {relative}")
        return candidate

    @staticmethod
    def _read_file(path: Path) -> str:
        if path.stat().st_size > MAX_SKILL_FILE_BYTES:
            raise ValueError(f"Skill file exceeds {MAX_SKILL_FILE_BYTES} bytes.")
        return path.read_text(encoding="utf-8")
