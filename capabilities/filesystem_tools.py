import os
import re
from pathlib import Path

from core.sensitive_paths import is_sensitive_path


class FileAccess:
    """Read-only filesystem access confined to PRIME\\\\\\\\\\\\\\\'s dedicated workspace."""

    MAX_READ_BYTES = 200_000

    def __init__(self, workspace_dir):
        self.workspace_root = Path(workspace_dir).expanduser().resolve()
        self.workspace_root.mkdir(parents=True, exist_ok=True)
        self.allowed_roots = [self.workspace_root]
        self.root_permissions = {}

    def grant_root(self, root, operations):
        root = Path(root).expanduser().resolve(strict=True)
        if root not in self.allowed_roots:
            self.allowed_roots.append(root)
        self.root_permissions[root] = set(operations)

    def _safe_path(self, raw_path, operation="read"):
        if not isinstance(raw_path, str) or not raw_path.strip():
            raise ValueError("A non-empty filesystem path is required.")

        path = Path(raw_path).expanduser()
        if not path.is_absolute():
            # Relative paths are always workspace-relative, never process-CWD-relative.
            path = self.workspace_root / path

        resolved = path.resolve(strict=False)
        matched = next((root for root in self.allowed_roots
                        if resolved == root or root in resolved.parents), None)
        if matched is None:
            raise PermissionError(
                "This path is outside PRIME\\\\\\\\\\\\\\\'s workspace. "
                "Explicit user approval is required before accessing an external folder."
            )
        relative_to_root = resolved.relative_to(matched)
        if is_sensitive_path(Path(matched.name) / relative_to_root):
            raise PermissionError("Credential and session paths are blocked from model-readable filesystem access.")
        if matched in self.root_permissions and operation not in self.root_permissions[matched]:
            raise PermissionError("External folder grant does not include: " + operation)

        if not resolved.exists():
            raise FileNotFoundError(
                f"Path does not exist inside PRIME\\\\\\\\\\\\\\\'s workspace: {resolved}"
            )
        return resolved

    def _is_skills_path(self, path):
        skills_root = self.workspace_root / "skills"
        return path == skills_root or skills_root in path.parents

    def list_directory(self, raw_path="."):
        path = self._safe_path(raw_path, "list")
        if is_sensitive_path(path):
            raise PermissionError("Credential and session directories are blocked from model-readable filesystem access.")
        if self._is_skills_path(path):
            raise PermissionError("Use load_skill and read_skill_reference for on-demand skill access; bulk skill-directory browsing is blocked.")
        if not path.is_dir():
            return {"error": "Path is not a directory.", "path": str(path)}

        entries = []
        for item in sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
            if is_sensitive_path(item.name):
                continue
            entry = {"name": item.name}
            if item.is_symlink():
                try:
                    target = item.resolve(strict=False)
                    inside_workspace = (
                        target == self.workspace_root
                        or self.workspace_root in target.parents
                    )
                except (OSError, RuntimeError):
                    inside_workspace = False
                entry["type"] = "symlink" if inside_workspace else "blocked_symlink"
            else:
                entry["type"] = "directory" if item.is_dir() else "file"
            entries.append(entry)

        return {"path": str(path), "entries": entries}

    def read_file(self, raw_path):
        path = self._safe_path(raw_path, "read")
        if is_sensitive_path(path):
            raise PermissionError("Credential and session files are blocked from model-readable file access.")
        if self._is_skills_path(path):
            raise PermissionError("Use the central skill index and selected-skill loader; direct bulk skill-file reads are blocked.")
        if path.name.casefold() == "ai_server.py":
            raise PermissionError("AI_Server.py is a separate project and is excluded from PRIME file access.")
        if not path.is_file():
            return {"error": "Path is not a file.", "path": str(path)}

        size = path.stat().st_size
        if size > self.MAX_READ_BYTES:
            return {
                "error": (
                    f"File is too large to read ({size} bytes; "
                    f"limit {self.MAX_READ_BYTES})."
                ),
                "path": str(path),
            }

        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return {
                "error": "File is not valid UTF-8 text; binary files are not supported.",
                "path": str(path),
            }
        return {"path": str(path), "content": content}


class SkillAccess:
    """Read-only access to installed skills confined to PRIME_WORKSPACE/skills."""

    MAX_SKILL_BYTES = 150_000
    MAX_REFERENCE_BYTES = 150_000
    SKILL_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    MAX_INDEX_BYTES = 30_000

    def __init__(self, workspace_dir):
        self.skills_root = Path(workspace_dir).expanduser().resolve() / "skills"
        self.index_path = self.skills_root / "INDEX.md"
        self.skills_root.mkdir(parents=True, exist_ok=True)

    def _index_text(self):
        if self.index_path.is_symlink() or not self.index_path.is_file():
            raise FileNotFoundError("The central skills/INDEX.md file is missing.")
        return self._read_text(self.index_path, self.MAX_INDEX_BYTES)

    def _index_entries(self):
        """Parse skill IDs and one-line summaries from the single central index."""
        entries = []
        current = None
        description_lines = []
        for line in self._index_text().splitlines():
            heading = line.strip()[4:].strip() if line.strip().startswith("### ") else None
            if heading and not self.SKILL_ID.fullmatch(heading):
                heading = None
            if heading:
                if current:
                    description = " ".join(description_lines).strip()
                    entries.append({"skill": current, "description": description[:220]})
                current = heading
                description_lines = []
            elif current and line.strip():
                if line.startswith("- **Purpose:**") or line.startswith("- **Use when:**"):
                    description_lines.append(line.split(":", 1)[1].strip().strip("*").strip())
        if current:
            description = " ".join(description_lines).strip()
            entries.append({"skill": current, "description": description[:220]})
        return entries

    def _skill_dir(self, skill):
        if not isinstance(skill, str) or not self.SKILL_ID.fullmatch(skill):
            raise ValueError("Invalid skill identifier. Use the exact lowercase skill name.")
        if skill not in {entry["skill"] for entry in self._index_entries()}:
            raise FileNotFoundError("Skill is not listed in the central INDEX.md: " + skill)
        candidate = self.skills_root / skill
        if candidate.is_symlink():
            raise PermissionError("Skill folders cannot be symlinks.")
        resolved = candidate.resolve(strict=False)
        if resolved.parent != self.skills_root or not resolved.is_dir():
            raise FileNotFoundError("Installed skill not found: " + skill)
        return resolved

    @staticmethod
    def _read_text(path, limit):
        if path.is_symlink() or not path.is_file():
            raise PermissionError("Only regular skill text files can be read.")
        size = path.stat().st_size
        if size > limit:
            raise ValueError("Skill file exceeds the " + str(limit) + "-byte read limit.")
        try:
            return path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("Skill resource is not UTF-8 text.") from exc

    def catalogue(self):
        # Deliberately do not enumerate folders or read every SKILL.md at startup.
        return self._index_entries()

    def catalogue_text(self):
        """Return only concise active skill summaries for the model prompt."""
        entries = self.catalogue()
        lines = ["Use these installed skills for relevant non-trivial work:"]
        lines.extend(
            f"- {item['skill']}: {item['description']}"
            for item in entries
        )
        return "\n".join(lines)

    def discover_skills(self, query=""):
        entries = self.catalogue()
        terms = {term.lower() for term in re.findall(r"[a-z0-9]+", str(query))}
        if terms:
            ranked = []
            for item in entries:
                haystack = (item["skill"] + " " + item["description"]).lower()
                score = sum(1 for term in terms if term in haystack)
                if score:
                    ranked.append((score, item))
            entries = [item for _, item in sorted(ranked, key=lambda pair: pair[0], reverse=True)]
        entries = entries[:3]
        return {
            "query": query,
            "skills": entries,
            "index": "INDEX.md",
            "instruction": "This result comes from the central index. Load only the selected skill; read references selectively."
        }

    def load_skill(self, skill):
        """Load only the tiny first-read guide; the model chooses the next file."""
        folder = self._skill_dir(skill)
        return {
            "skill": skill,
            "file": "QUICKSTART.md",
            "content": self._read_text(folder / "QUICKSTART.md", 4_000),
            "next_step": (
                "Read SKILL.md with read_skill_reference only if this skill is "
                "relevant to the task; then select only the required topic/reference."
            )
        }

    def read_skill_reference(self, skill, reference):
        folder = self._skill_dir(skill)
        if not isinstance(reference, str) or not reference.strip():
            raise ValueError("A relative skill reference path is required.")
        relative = Path(reference.replace("\\", "/"))
        if relative.is_absolute() or any(part in {"", ".", ".."} for part in relative.parts):
            raise PermissionError("Reference must be a clean relative path inside the selected skill.")
        if any(part.startswith(".") for part in relative.parts):
            raise PermissionError("Hidden skill files are not readable.")
        current = folder
        for part in relative.parts:
            current = current / part
            if current.is_symlink():
                raise PermissionError("Symlinks are not allowed in skill references.")
        resolved = current.resolve(strict=False)
        if folder not in resolved.parents:
            raise PermissionError("Reference escapes the selected skill folder.")
        return {
            "skill": skill,
            "file": relative.as_posix(),
            "content": self._read_text(resolved, self.MAX_REFERENCE_BYTES)
        }

    def propose_skill_improvement(self, skill, suggestion, reason):
        """Return a review-only improvement proposal; never modify installed skills."""
        self._skill_dir(skill)
        if not isinstance(suggestion, str) or not suggestion.strip():
            raise ValueError("A non-empty improvement suggestion is required.")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("A non-empty reason is required.")
        suggestion = suggestion.strip()
        reason = reason.strip()
        return {
            "status": "proposal_only",
            "skill": skill,
            "suggestion": suggestion,
            "reason": reason,
            # Keep the previous result key for any existing consumers.
            "proposal": suggestion,
            "note": "No skill files were changed. The user must manually review and apply this proposal."
        }
