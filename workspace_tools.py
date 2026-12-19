"""Workspace and terminal capabilities for PRIME V2.

File operations are confined to the configured workspace unless the user
explicitly approves an outside-workspace path. Terminal commands always
require explicit approval.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Callable


READ_TOOL = {
    "type": "function",
    "function": {
        "name": "workspace_read",
        "description": "Inspect the workspace: list directories, read UTF-8 text files, search files, or inspect file information.",
        "parameters": {
            "type": "object",
            "properties": {
                "operation": {"type": "string", "enum": ["list_directory", "read_file", "search_files", "get_file_info"]},
                "path": {"type": "string", "description": "Workspace-relative path; defaults to the workspace root."},
                "query": {"type": "string", "description": "Search text or regular expression for search_files."},
                "regex": {"type": "boolean"},
                "case_sensitive": {"type": "boolean"},
                "max_results": {"type": "integer", "description": "Maximum search matches, 1-200; default 50."}
            },
            "required": ["operation"],
            "additionalProperties": False
        }
    }
}

WRITE_TOOL = {
    "type": "function",
    "function": {
        "name": "workspace_write",
        "description": "Create, edit, append, move, copy, or delete workspace files and directories. ALWAYS provide path. For move_file/copy_file, path is the source and destination is also required. replace_text requires old_text and new_text; delete_file requires path. For large complete files, use workspace_generate_file instead.",
        "parameters": {
            "type": "object",
            "properties": {
                "operation": {"type": "string", "enum": ["create_file", "create_directory", "edit_file", "replace_text", "append_file", "move_file", "copy_file", "delete_file"]},
                "path": {"type": "string", "description": "Target path, relative to workspace unless absolute."},
                "source": {"type": "string", "description": "Source path for move_file or copy_file."},
                "destination": {"type": "string", "description": "Destination path for move_file or copy_file."},
                "content": {"type": "string", "description": "New file content or replacement content."},
                "old_text": {"type": "string", "description": "Exact text to replace."},
                "new_text": {"type": "string", "description": "Replacement text."},
                "line_start": {"type": "integer", "description": "First 1-based line to replace."},
                "line_end": {"type": "integer", "description": "Last 1-based line to replace, inclusive."},
                "overwrite": {"type": "boolean"},
                "recursive": {"type": "boolean", "description": "Allow deleting a non-empty directory."},
                "count": {"type": "integer", "description": "Number of exact replacements; 0 means all."}
            },
            "required": ["operation", "path"],
            "additionalProperties": False
        }
    }
}

GENERATE_FILE_TOOL = {
    "type": "function",
    "function": {
        "name": "workspace_generate_file",
        "description": (
            "Generate a complete large text file through a separate model streaming request. "
            "Use this instead of workspace_write when the file is large (for example, a full "
            "HTML/CSS/JS page). Recent conversation context is supplied automatically; provide "
            "a clear summary of the file requirements and latest corrections. "
            "The generated content is not included in tool-call arguments. Existing files are "
            "preserved unless overwrite is explicitly true."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Destination path, relative to the PRIME workspace unless absolute."},
                "instructions": {"type": "string", "description": "Complete requirements for the file contents."},
                "overwrite": {"type": "boolean", "description": "Must be true to replace an existing file."}
            },
            "required": ["path", "instructions"],
            "additionalProperties": False
        }
    }
}


TERMINAL_TOOL = {
    "type": "function",
    "function": {
        "name": "terminal_run",
        "description": "Run a command in Windows PowerShell or WSL. Every command requires explicit user approval. Default working directory is the PRIME workspace.",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {"type": "string"},
                "shell": {"type": "string", "enum": ["powershell", "wsl"]},
                "cwd": {"type": "string"},
                "timeout": {"type": "integer", "description": "Timeout in seconds, 1-300; defaults to 120."}
            },
            "required": ["command"],
            "additionalProperties": False
        }
    }
}

_SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache"}


class WorkspaceTools:
    def __init__(
        self,
        workspace_root: str | Path,
        approval_callback: Callable[[str, dict[str, Any]], bool] | None = None,
    ) -> None:
        self.root = Path(workspace_root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.approval_callback = approval_callback

    def _path(self, raw: Any, *, default_root: bool = False) -> Path:
        if raw is None and default_root:
            candidate = self.root
        elif not isinstance(raw, str) or not raw.strip():
            raise ValueError("A non-empty path is required.")
        else:
            supplied = Path(raw).expanduser()
            candidate = supplied if supplied.is_absolute() else self.root / supplied
        if candidate.is_symlink():
            raise ValueError("Direct symlink operations are not supported.")
        resolved = candidate.resolve()
        try:
            resolved.relative_to(self.root)
        except ValueError:
            if self.approval_callback is None or not self.approval_callback(
                "workspace_path_outside_root", {"path": str(resolved), "workspace": str(self.root)}
            ):
                raise PermissionError(f"Path is outside the PRIME workspace: {resolved}")
        return resolved

    def _atomic_write(self, path: Path, data: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temp_name = tempfile.mkstemp(prefix=".prime-", suffix=".tmp", dir=str(path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp_name, path)
        except Exception:
            try:
                os.unlink(temp_name)
            except OSError:
                pass
            raise

    def read(self, args: dict[str, Any]) -> dict[str, Any]:
        op = args.get("operation")
        path = self._path(args.get("path"), default_root=True)
        if op == "list_directory":
            if not path.is_dir():
                raise NotADirectoryError(str(path))
            entries = []
            for item in sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
                info = {"name": item.name, "type": "directory" if item.is_dir() else "file"}
                if item.is_file():
                    info["size"] = item.stat().st_size
                entries.append(info)
            return {"ok": True, "operation": op, "path": str(path), "entries": entries}
        if op == "read_file":
            if not path.is_file():
                raise FileNotFoundError(str(path))
            try:
                with path.open("r", encoding="utf-8", newline="") as stream:
                    content = stream.read()
            except UnicodeDecodeError as exc:
                raise ValueError(f"File is not valid UTF-8 text: {path}") from exc
            return {"ok": True, "operation": op, "path": str(path), "content": content}
        if op == "get_file_info":
            if not path.exists():
                raise FileNotFoundError(str(path))
            stat = path.stat()
            return {"ok": True, "operation": op, "path": str(path),
                    "type": "directory" if path.is_dir() else "file",
                    "size": stat.st_size, "modified": stat.st_mtime}
        if op == "search_files":
            query = args.get("query")
            if not isinstance(query, str) or not query:
                raise ValueError("search_files requires a non-empty query.")
            flags = 0 if args.get("case_sensitive", False) else re.IGNORECASE
            try:
                pattern = re.compile(query if args.get("regex", False) else re.escape(query), flags)
            except re.error as exc:
                raise ValueError(f"Invalid search pattern: {exc}") from exc
            limit = args.get("max_results", 50)
            if type(limit) is not int or not 1 <= limit <= 200:
                raise ValueError("max_results must be an integer from 1 to 200.")
            if not path.is_dir():
                raise NotADirectoryError(str(path))
            matches = []
            for file_path in path.rglob("*"):
                if any(part in _SKIP_DIRS for part in file_path.parts) or not file_path.is_file():
                    continue
                try:
                    if file_path.stat().st_size > 2_000_000:
                        continue
                    with file_path.open("r", encoding="utf-8", newline="") as stream:
                        lines = stream.read().splitlines()
                except (OSError, UnicodeError):
                    continue
                for number, line in enumerate(lines, 1):
                    if pattern.search(line):
                        matches.append({"path": str(file_path), "line": number, "text": line[:500]})
                        if len(matches) >= limit:
                            return {"ok": True, "operation": op, "matches": matches, "truncated": True}
            return {"ok": True, "operation": op, "matches": matches, "truncated": False}
        raise ValueError("operation must be list_directory, read_file, search_files, or get_file_info.")

    def write(self, args: dict[str, Any]) -> dict[str, Any]:
        op = args.get("operation")
        overwrite = bool(args.get("overwrite", False))
        if op in {"move_file", "copy_file"}:
            source = self._path(args.get("source") or args.get("path"))
            destination = self._path(args.get("destination"))
            if source == self.root:
                raise PermissionError("Moving or copying the workspace root is not allowed.")
            if not source.exists():
                raise FileNotFoundError(str(source))
            if destination.exists():
                if not overwrite:
                    raise FileExistsError(str(destination))
                if destination.is_dir():
                    shutil.rmtree(destination)
                else:
                    destination.unlink()
            destination.parent.mkdir(parents=True, exist_ok=True)
            if op == "move_file":
                shutil.move(str(source), str(destination))
            elif source.is_dir():
                shutil.copytree(source, destination)
            else:
                shutil.copy2(source, destination)
            return {"ok": True, "operation": op, "source": str(source), "destination": str(destination)}

        path = self._path(args.get("path"))
        if op == "create_directory":
            path.mkdir(parents=True, exist_ok=overwrite)
            return {"ok": True, "operation": op, "path": str(path)}
        if op == "create_file":
            content = args.get("content", "")
            if not isinstance(content, str):
                raise ValueError("content must be a string.")
            if path.exists() and not overwrite:
                raise FileExistsError(str(path))
            self._atomic_write(path, content)
            return {"ok": True, "operation": op, "path": str(path), "bytes": path.stat().st_size}
        if op == "append_file":
            content = args.get("content")
            if not isinstance(content, str):
                raise ValueError("append_file requires string content.")
            if path.exists():
                with path.open("r", encoding="utf-8", newline="") as stream:
                    existing = stream.read()
            else:
                existing = ""
            self._atomic_write(path, existing + content)
            return {"ok": True, "operation": op, "path": str(path), "bytes": path.stat().st_size}
        if op == "edit_file":
            if not path.is_file():
                raise FileNotFoundError(str(path))
            start, end, content = args.get("line_start"), args.get("line_end"), args.get("content")
            if type(start) is not int or type(end) is not int or start < 1 or end < start:
                raise ValueError("edit_file requires valid 1-based line_start and inclusive line_end.")
            if not isinstance(content, str):
                raise ValueError("edit_file requires string content.")
            with path.open("r", encoding="utf-8", newline="") as stream:
                raw = stream.read()
            newline = "\r\n" if "\r\n" in raw else "\n"
            lines = raw.splitlines(keepends=True)
            if end > len(lines):
                raise ValueError(f"line_end {end} exceeds file length ({len(lines)} lines).")
            replacement = content.replace("\r\n", "\n").replace("\r", "\n").replace("\n", newline)
            if replacement and not replacement.endswith(newline):
                replacement += newline
            updated = "".join(lines[:start - 1]) + replacement + "".join(lines[end:])
            self._atomic_write(path, updated)
            return {"ok": True, "operation": op, "path": str(path), "lines_replaced": end - start + 1}
        if op == "replace_text":
            if not path.is_file():
                raise FileNotFoundError(str(path))
            old, new = args.get("old_text"), args.get("new_text")
            count = args.get("count", 1)
            if not isinstance(old, str) or not old:
                raise ValueError("replace_text requires non-empty old_text.")
            if not isinstance(new, str) or type(count) is not int or count < 0:
                raise ValueError("new_text must be a string and count must be a non-negative integer.")
            with path.open("r", encoding="utf-8", newline="") as stream:
                original = stream.read()
            found = original.count(old)
            if not found:
                raise ValueError("old_text was not found; file was not changed.")
            if count and found < count:
                raise ValueError(f"Requested {count} replacements but found only {found}.")
            actual = found if count == 0 else count
            updated = original.replace(old, new, actual)
            self._atomic_write(path, updated)
            return {"ok": True, "operation": op, "path": str(path), "replacements": actual}
        if op == "delete_file":
            if path == self.root:
                raise PermissionError("Deleting the workspace root is not allowed.")
            if not path.exists():
                raise FileNotFoundError(str(path))
            if path.is_dir():
                shutil.rmtree(path) if args.get("recursive", False) else path.rmdir()
            else:
                path.unlink()
            return {"ok": True, "operation": op, "path": str(path)}
        raise ValueError("Unsupported workspace_write operation.")

    def generate_file(
        self,
        args: dict[str, Any],
        generate_content: Callable[..., str],
    ) -> dict[str, Any]:
        """Generate a complete file separately, then atomically commit verified content."""
        path = self._path(args.get("path"))
        instructions = args.get("instructions")
        overwrite = args.get("overwrite", False)

        if not isinstance(instructions, str) or not instructions.strip():
            raise ValueError("workspace_generate_file requires non-empty instructions.")
        if len(instructions) > 12000:
            raise ValueError("Generation instructions are too long; keep them under 12000 characters.")
        if type(overwrite) is not bool:
            raise ValueError("overwrite must be a boolean.")
        if path.exists() and not overwrite:
            raise FileExistsError(f"{path} already exists; set overwrite=true only when replacement is intended.")
        if path.exists() and not path.is_file():
            raise IsADirectoryError(str(path))

        content = generate_content(
            instructions,
            context=args.get("_prime_conversation_context", ""),
        )
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Generation returned empty content; destination was not changed.")

        self._atomic_write(path, content)
        with path.open("r", encoding="utf-8", newline="") as stream:
            verified = stream.read()
        if verified != content:
            raise OSError("Generated file verification failed after writing.")
        return {
            "ok": True,
            "operation": "workspace_generate_file",
            "path": str(path),
            "bytes": path.stat().st_size,
            "characters": len(content),
        }

    def terminal(self, args: dict[str, Any]) -> dict[str, Any]:
        command = args.get("command")
        if not isinstance(command, str) or not command.strip():
            raise ValueError("command must be a non-empty string.")
        shell = args.get("shell", "powershell")
        if shell not in {"powershell", "wsl"}:
            raise ValueError("shell must be powershell or wsl.")
        cwd = self._path(args.get("cwd"), default_root=True)
        if not cwd.is_dir():
            raise NotADirectoryError(str(cwd))
        timeout = args.get("timeout", 120)
        if type(timeout) is not int or not 1 <= timeout <= 300:
            raise ValueError("timeout must be an integer from 1 to 300 seconds.")
        argv = (
            ["powershell.exe", "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", command]
            if shell == "powershell"
            else ["wsl.exe", "--cd", str(cwd), "--exec", "sh", "-lc", command]
        )
        try:
            result = subprocess.run(argv, cwd=str(cwd), capture_output=True, text=True,
                                    encoding="utf-8", errors="replace", timeout=timeout, check=False)
        except FileNotFoundError as exc:
            raise RuntimeError(f"{shell} executable was not found.") from exc
        except subprocess.TimeoutExpired as exc:
            raise TimeoutError(f"Command exceeded {timeout} seconds.") from exc
        return {"ok": result.returncode == 0, "operation": "terminal_run", "shell": shell,
                "cwd": str(cwd), "returncode": result.returncode,
                "stdout": result.stdout[-20000:], "stderr": result.stderr[-10000:]}


def register_workspace_tools(
    executor: Any,
    workspace_root: str | Path,
    approval_callback: Callable[[str, dict[str, Any]], bool] | None = None,
    generate_content: Callable[..., str] | None = None,
) -> WorkspaceTools:
    workspace = WorkspaceTools(workspace_root, approval_callback)
    executor.register(READ_TOOL, workspace.read)
    executor.register(WRITE_TOOL, workspace.write)
    if generate_content is not None:
        executor.register(
            GENERATE_FILE_TOOL,
            lambda args: workspace.generate_file(args, generate_content),
        )
    executor.register(TERMINAL_TOOL, workspace.terminal, requires_approval=True)
    return workspace
