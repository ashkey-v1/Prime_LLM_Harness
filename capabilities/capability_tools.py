"""Safe, standard-library capability handlers for PRIME\\\\\\\'s six-phase runtime.

All filesystem operations are confined to configured roots. Mutations are invoked
only after the central runtime obtains an exact, one-use user approval.
"""
import csv
import ctypes
import difflib
import hashlib
import ipaddress
import html
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

from core.sensitive_paths import is_sensitive_path


class _TextExtractor(HTMLParser):
    """Extract readable page text plus lightweight metadata and navigable links."""
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0
        self.title_parts = []
        self.description = ""
        self.canonical = ""
        self.links = []
        self._in_title = False
        self._anchor = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("script", "style", "noscript", "svg"):
            self.skip += 1
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            name = (attrs.get("name") or attrs.get("property") or "").lower()
            if name in {"description", "og:description", "twitter:description"} and not self.description:
                self.description = (attrs.get("content") or "").strip()
        elif tag == "link" and (attrs.get("rel") or "").lower() == "canonical":
            self.canonical = attrs.get("href") or ""
        elif tag == "a" and attrs.get("href"):
            self._anchor = {"url": attrs["href"], "text": ""}

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg") and self.skip:
            self.skip -= 1
        elif tag == "title":
            self._in_title = False
        elif tag == "a" and self._anchor is not None:
            self._anchor["text"] = " ".join(self._anchor["text"].split())
            self.links.append(self._anchor)
            self._anchor = None

    def handle_data(self, data):
        if self.skip or not data.strip():
            return
        clean = data.strip()
        self.parts.append(clean)
        if self._in_title:
            self.title_parts.append(clean)
        if self._anchor is not None:
            self._anchor["text"] += " " + clean


class PrimeCapabilities:
    MAX_TEXT = 1_000_000
    MAX_WEB_BYTES = 1_500_000
    ALLOWED_COMMANDS = {"python_version", "git_status", "git_diff", "list_directory"}

    def __init__(self, workspace, project_root, file_access=None):
        self.workspace = Path(workspace).resolve()
        self.project = Path(project_root).resolve()
        self.file_access = file_access
        self.external_grants = {}
        self.pending_patches = {}

    def _path(self, raw, *, project=False, must_exist=True, operation="read"):
        if not isinstance(raw, str) or not raw.strip():
            raise ValueError("A non-empty path is required.")
        base = self.project if project else self.workspace
        p = Path(raw).expanduser()
        if not p.is_absolute():
            primary = base / p
            # Existing project files may be addressed relative to either the project
            # root or PRIME_WORKSPACE. Resolve the preferred root first, then the
            # other configured root; never search outside these roots.
            if must_exist and not primary.exists():
                alternate_root = self.workspace if project else self.project
                alternate = alternate_root / p
                if alternate.exists():
                    primary = alternate
            p = primary
        # Check the lexical path before resolving so even in-root symlinks are rejected.
        for component in (p, *p.parents):
            try:
                if component.exists() and component.is_symlink():
                    raise PermissionError("Symlinks are not allowed for PRIME file operations.")
            except OSError:
                raise PermissionError("Unable to safely inspect this path.")
        resolved = p.resolve(strict=False)
        skills_root = self.workspace / "skills"
        if resolved == skills_root or skills_root in resolved.parents:
            raise PermissionError("Use SkillAccess load_skill/read_skill_reference for on-demand skill access; bulk skill-directory access is blocked.")
        if project and resolved.name.casefold() == "ai_server.py":
            raise PermissionError("AI_Server.py is a separate project and is excluded from PRIME inspection and editing.")
        roots = [self.workspace, self.project] if project else [self.workspace, *self.external_grants.keys()]
        matched = next((root for root in roots if resolved == root or root in resolved.parents), None)
        if matched is None:
            raise PermissionError("Path is outside PRIME\\\\\\\'s workspace/project roots and approved external folders.")
        relative_to_root = resolved.relative_to(matched)
        if is_sensitive_path(Path(matched.name) / relative_to_root):
            raise PermissionError("Credential and session paths are blocked from PRIME file operations.")
        if matched in self.external_grants and operation not in self.external_grants[matched]:
            raise PermissionError("External folder grant does not include: " + operation)
        # Reject symlinks in every existing path component.
        cur = Path(resolved.anchor)
        for part in resolved.parts[1:]:
            cur = cur / part
            if cur.exists() and cur.is_symlink():
                raise PermissionError("Symlinks are not allowed for this operation.")
        if must_exist and not resolved.exists():
            if project:
                attempted = [str((self.project / Path(raw)).resolve(strict=False)),
                             str((self.workspace / Path(raw)).resolve(strict=False))]
                raise FileNotFoundError(
                    "File not found. Relative paths are checked against the project and "
                    "PRIME workspace roots. Tried: " + " | ".join(dict.fromkeys(attempted))
                )
            raise FileNotFoundError(str(resolved))
        return resolved

    def _read(self, path):
        if path.name.casefold() == "ai_server.py":
            raise PermissionError("AI_Server.py is a separate project and is excluded from PRIME file access.")
        if is_sensitive_path(path):
            raise PermissionError("Credential and session files are blocked from model-readable file access.")
        if path.stat().st_size > self.MAX_TEXT:
            raise ValueError("File exceeds the 1 MB text-read limit.")
        return path.read_text(encoding="utf-8")

    def request_path_access(self, path, operations, reason):
        root=Path(path).expanduser().resolve(strict=True)
        if not root.is_dir() or root.parent == root:
            raise PermissionError("Choose an existing non-root directory.")
        protected={"windows","system32","program files","program files (x86)","programdata","etc","usr","bin","sbin","boot","proc","sys","dev"}
        if any(part.casefold() in protected for part in root.parts):
            raise PermissionError("Operating-system directories cannot be granted.")
        allowed={"list","read","search"}
        if not isinstance(operations,list) or not operations or any(op not in allowed for op in operations):
            raise PermissionError("External access is read-only: choose list, read and/or search.")
        self.external_grants[root]=set(operations)
        if self.file_access is not None:
            self.file_access.grant_root(root, operations)
        return {"granted":True,"path":str(root),"operations":sorted(set(operations)),
                "scope":"current PRIME session only","reason":reason,"write_access":False}

    def _reject_external_write(self, path):
        target=Path(path).resolve(strict=False)
        if any(target == root or root in target.parents for root in self.external_grants):
            raise PermissionError("External folder grants are read-only. Copy files into PRIME_WORKSPACE before editing.")

    def search_files(self, query, path="."):
        root = self._path(path, operation="search")
        q = query.casefold()
        hits = []
        for current, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", "node_modules", ".venv", "venv", "skills"} and not is_sensitive_path(d)]
            for name in dirs + files:
                item = Path(current) / name
                if is_sensitive_path(item.name): continue
                if item.name.casefold() == "ai_server.py":
                    continue
                if q in name.casefold():
                    hits.append({"path": str(item), "match": "filename"})
            for name in files:
                item = Path(current) / name
                if is_sensitive_path(item.name): continue
                if item.name.casefold() == "ai_server.py":
                    continue
                if item.name.casefold() in {".env", ".env.local", ".env.production", "credentials.json", "secrets.json"} or item.suffix.casefold() in {".pem", ".key", ".p12", ".pfx"}:
                    continue
                try:
                    if item.stat().st_size <= 200_000 and q in item.read_text(encoding="utf-8").casefold():
                        hits.append({"path": str(item), "match": "content"})
                except (OSError, UnicodeError):
                    pass
                if len(hits) >= 100:
                    return {"query": query, "results": hits, "truncated": True}
        return {"query": query, "results": hits, "truncated": False}

    def get_file_info(self, path):
        p = self._path(path)
        s = p.stat()
        return {"path": str(p), "name": p.name, "type": "directory" if p.is_dir() else "file",
                "size_bytes": s.st_size, "modified": datetime.fromtimestamp(s.st_mtime, timezone.utc).isoformat()}

    def compare_files(self, path_a, path_b):
        a, b = self._path(path_a), self._path(path_b)
        diff = list(difflib.unified_diff(self._read(a).splitlines(True), self._read(b).splitlines(True),
                                         fromfile=str(a), tofile=str(b)))
        return {"identical": not diff, "diff": "".join(diff)[:30000]}

    def find_duplicates(self, path="."):
        root = self._path(path)
        sizes = {}
        for current, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", "node_modules", "venv", "skills"} and not is_sensitive_path(d)]
            for name in files:
                p = Path(current) / name
                if is_sensitive_path(p.name): continue
                try:
                    size = p.stat().st_size
                    if size:
                        sizes.setdefault(size, []).append(p)
                except OSError:
                    continue
        groups = {}
        for size, paths in sizes.items():
            if len(paths) < 2:
                continue
            for p in paths:
                h = hashlib.sha256()
                with p.open("rb") as f:
                    for chunk in iter(lambda: f.read(65536), b""):
                        h.update(chunk)
                groups.setdefault(h.hexdigest(), []).append(str(p))
        return {"duplicates": [v for v in groups.values() if len(v) > 1]}

    @staticmethod
    def _backup_path(path):
        candidate = Path(str(path) + ".prime.bak")
        index = 1
        while candidate.exists():
            candidate = Path(str(path) + f".prime.{index}.bak")
            index += 1
        return candidate

    def _atomic_text_update(self, path, content):
        """Create one safety backup, then atomically replace a UTF-8 text file."""
        backup = self._backup_path(path)
        if backup.exists():
            raise FileExistsError("Backup already exists; refusing to overwrite it.")
        shutil.copy2(path, backup)
        temp = path.with_name(path.name + ".prime.tmp")
        try:
            temp.write_text(content, encoding="utf-8", newline="")
            os.replace(temp, path)
        finally:
            if temp.exists():
                temp.unlink()
        return backup

    def preview_mutation(self, name, args):
        path = args.get("path")
        if name == "apply_patch":
            patch = self.pending_patches.get(args.get("patch_id"))
            if not patch:
                raise FileNotFoundError("Proposed patch not found or already applied.")
            target = self._path(patch["path"], project=True, operation="write")
            self._reject_external_write(target)
            if self._read(target) != patch["original"]:
                raise RuntimeError("Source file changed after the patch was proposed; regenerate the patch.")
            diff = "".join(difflib.unified_diff(patch["original"].splitlines(True), patch["replacement"].splitlines(True),
                                                fromfile=str(target) + " (current)", tofile=str(target) + " (proposed)"))
            return {"operation": name, "patch_id": args["patch_id"], "target": str(target),
                    "diff": diff[:16000], "backup": str(self._backup_path(target))}
        if name == "create_file":
            p = self._path(path, must_exist=False)
            self._reject_external_write(p)
            if p.exists():
                raise FileExistsError("Target already exists; overwrite is never implicit.")
            return {"operation": name, "target": str(p), "preview": args.get("content", "")[:4000]}
        if name == "create_directory":
            p = self._path(path, must_exist=False)
            self._reject_external_write(p)
            if p.exists():
                raise FileExistsError("Directory target already exists; no changes were made.")
            return {"operation": name, "target": str(p),
                    "parent": str(p.parent), "creates_only": "one new directory"}
        if name == "edit_file":
            p = self._path(path)
            self._reject_external_write(p)
            old = self._read(p)
            new = args.get("content", "")
            diff = "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                                fromfile=str(p)+" (current)", tofile=str(p)+" (proposed)"))
            return {"operation": name, "target": str(p), "diff": diff[:12000], "backup": str(self._backup_path(p))}
        if name in ("replace_in_file", "append_file"):
            p = self._path(path, project=True)
            self._reject_external_write(p)
            old = self._read(p)
            if name == "replace_in_file":
                needle = args.get("old_text")
                replacement = args.get("new_text")
                if not isinstance(needle, str) or not needle:
                    raise ValueError("old_text must be a non-empty exact string.")
                if not isinstance(replacement, str):
                    raise ValueError("new_text must be a string.")
                count = old.count(needle)
                if count != 1:
                    raise ValueError(f"Expected old_text to match exactly once; found {count}. No changes were made.")
                new = old.replace(needle, replacement, 1)
            else:
                addition = args.get("content")
                if not isinstance(addition, str) or not addition:
                    raise ValueError("content must be a non-empty string.")
                new = old + addition
            diff = "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                                fromfile=str(p) + " (current)", tofile=str(p) + " (proposed)"))
            return {"operation": name, "target": str(p), "matched_lines_preview": diff[:12000],
                    "backup": str(self._backup_path(p)), "preserves_unmodified_content": True}
        if name in ("copy_file", "move_file"):
            src, dst = self._path(args["source"]), self._path(args["destination"], must_exist=False)
            self._reject_external_write(src)
            self._reject_external_write(dst)
            if dst.exists():
                raise FileExistsError("Destination exists; overwrite is never implicit.")
            return {"operation": name, "source": str(src), "destination": str(dst)}
        if name == "delete_file":
            p = self._path(path)
            self._reject_external_write(p)
            if p.is_dir():
                raise IsADirectoryError("Directory deletion is not supported.")
            return {"operation": name, "target": str(p), "size_bytes": p.stat().st_size,
                    "confirmation": "This permanently deletes the selected workspace file."}
        raise ValueError("No mutation preview is defined for this operation.")

    def mutate(self, name, args):
        preview = self.preview_mutation(name, args)
        if name == "apply_patch":
            patch = self.pending_patches.get(args.get("patch_id"))
            if not patch:
                raise FileNotFoundError("Proposed patch not found or already applied.")
            p = Path(preview["target"])
            if self._read(p) != patch["original"]:
                raise RuntimeError("Source file changed after preview; regenerate the patch.")
            backup = self._atomic_text_update(p, patch["replacement"])
            preview["backup"] = str(backup)
            del self.pending_patches[args["patch_id"]]
        elif name == "create_file":
            p = Path(preview["target"]); p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("x", encoding="utf-8", newline="") as f: f.write(args["content"])
        elif name == "create_directory":
            p = Path(preview["target"])
            p.mkdir(parents=False, exist_ok=False)
        elif name == "edit_file":
            p = Path(preview["target"])
            backup = self._atomic_text_update(p, args["content"])
            preview["backup"] = str(backup)
        elif name in ("replace_in_file", "append_file"):
            p = Path(preview["target"])
            current = self._read(p)
            if name == "replace_in_file":
                needle = args["old_text"]
                if current.count(needle) != 1:
                    raise RuntimeError("File changed after preview or the exact match is no longer unique; no changes were made.")
                updated = current.replace(needle, args["new_text"], 1)
            else:
                updated = current + args["content"]
            backup = self._atomic_text_update(p, updated)
            preview["backup"] = str(backup)
        elif name == "copy_file":
            shutil.copy2(preview["source"], preview["destination"])
        elif name == "move_file":
            shutil.move(preview["source"], preview["destination"])
        elif name == "delete_file":
            Path(preview["target"]).unlink()
        return {"success": True, "operation": name, **preview}

    def read_project_file(self, path):
        p=self._path(path,project=True)
        sensitive_names={".env",".env.local",".env.production","credentials.json","secrets.json"}
        if p.name.casefold() in sensitive_names or p.suffix.casefold() in {".pem",".key",".p12",".pfx"}:
            raise PermissionError("Sensitive credential and key files are blocked from model-readable project access.")
        if any(part.casefold() in {".git","secrets","credentials"} for part in p.parts):
            raise PermissionError("Sensitive project paths are blocked.")
        return {"path":str(p),"content":self._read(p)}

    def inspect_project(self, path):
        root = self._path(path, project=True)
        files = []
        for current, dirs, names in os.walk(root):
            dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", "node_modules", "venv", ".venv", "skills"} and not is_sensitive_path(d)]
            for name in names:
                p = Path(current) / name
                if is_sensitive_path(p.name): continue
                if p.name.casefold() == "ai_server.py": continue
                files.append(str(p.relative_to(root)))
                if len(files) >= 500: break
            if len(files) >= 500: break
        extensions = {}
        for name in files:
            ext = Path(name).suffix.lower() or "[no extension]"
            extensions[ext] = extensions.get(ext, 0) + 1
        return {"root": str(root), "file_count_sampled": len(files), "extensions": extensions,
                "top_level": sorted(x.name for x in root.iterdir() if x.name.casefold() != "ai_server.py" and not is_sensitive_path(x.name))[:100], "sample_files": files[:200]}

    def search_code(self, query, path):
        root = self._path(path, project=True)
        hits = []
        for current, dirs, names in os.walk(root):
            dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", "node_modules", "venv", ".venv", "skills"} and not is_sensitive_path(d)]
            for name in names:
                p = Path(current) / name
                if is_sensitive_path(p.name): continue
                if p.name.casefold() == "ai_server.py": continue
                if p.suffix.lower() not in {".py", ".js", ".jsx", ".ts", ".tsx", ".html", ".css", ".json", ".md", ".toml", ".yaml", ".yml"}: continue
                try:
                    for no, line in enumerate(self._read(p).splitlines(), 1):
                        if query.casefold() in line.casefold():
                            hits.append({"file": str(p), "line": no, "text": line[:500]})
                            if len(hits) >= 100: return {"matches": hits, "truncated": True}
                except (OSError, UnicodeError, ValueError): pass
        return {"matches": hits, "truncated": False}

    def read_symbol(self, symbol, path):
        root = self._path(path, project=True)
        pattern = re.compile(r"^\s*(?:async\s+)?(?:def|class|function|const|let|var)\s+"+re.escape(symbol)+r"\b")
        found = []
        for current, dirs, names in os.walk(root):
            dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", "node_modules", "venv", ".venv", "skills"} and not is_sensitive_path(d)]
            for name in names:
                p=Path(current)/name
                if is_sensitive_path(p.name): continue
                if p.name.casefold() == "ai_server.py": continue
                if p.suffix.lower() not in {".py",".js",".jsx",".ts",".tsx"}: continue
                try:
                    lines=self._read(p).splitlines()
                    for i,line in enumerate(lines):
                        if pattern.search(line):
                            found.append({"file":str(p),"line":i+1,"context":"\
".join(lines[max(0,i-3):min(len(lines),i+35)])})
                except (OSError,UnicodeError,ValueError): pass
        return {"symbol":symbol,"definitions":found[:20]}

    def analyze_code(self, path, focus=""):
        p=self._path(path, project=True); text=self._read(p)
        result={"path":str(p),"bytes":len(text.encode()),"lines":len(text.splitlines()),"focus":focus}
        if p.suffix==".py":
            import ast
            try:
                tree=ast.parse(text); result["syntax"]="valid"
                result["definitions"]=[n.name for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
            except SyntaxError as e: result["syntax_error"]={"line":e.lineno,"message":e.msg}
        return result

    def propose_patch(self, path, instructions, replacement):
        p=self._path(path, project=True)
        old=self._read(p)
        if not isinstance(replacement,str) or not replacement.strip():
            raise ValueError("A complete proposed replacement is required.")
        if len(replacement.encode("utf-8")) > self.MAX_TEXT:
            raise ValueError("Proposed replacement exceeds the 1 MB limit.")
        patch_id=hashlib.sha256((str(p)+old+replacement+str(time.time_ns())).encode()).hexdigest()[:16]
        self.pending_patches[patch_id]={"path":str(p),"original":old,"replacement":replacement,"instructions":instructions}
        diff="".join(difflib.unified_diff(old.splitlines(True),replacement.splitlines(True),
                                          fromfile=str(p)+" (current)",tofile=str(p)+" (proposed)"))
        return {"patch_id":patch_id,"path":str(p),"instructions":instructions,
                "diff":diff[:16000],"note":"No source file was changed. Call apply_patch with this ID only after reviewing the diff."}

    def edit_document(self, path, content):
        p=self._path(path)
        if p.suffix.lower() not in {".txt",".md",".csv"}:
            raise ValueError("Guided document replacement currently supports TXT, Markdown and CSV; DOCX/XLSX/PDF originals are read-only.")
        return self.mutate("edit_file", {"path":path,"content":content})

    def run_tests(self, path, test_target):
        root=self._path(path,project=True)
        target=Path(test_target)
        if target.is_absolute() or ".." in target.parts: raise PermissionError("Test target must be project-relative.")
        allowed=target.as_posix()
        if not (allowed.startswith("tests/") or allowed.startswith("resources/tests/") or allowed.startswith("test_") or allowed.endswith("_test.py")):
            raise PermissionError("Only explicit test files under resources/tests/, legacy tests/, or named test_*.py are allowed.")
        testpath=(root/target).resolve()
        if root not in testpath.parents or not testpath.is_file(): raise FileNotFoundError(str(testpath))
        proc=subprocess.run([sys.executable,"-m","unittest",allowed.replace("/",".").removesuffix(".py")],
                             cwd=root,capture_output=True,text=True,timeout=120,shell=False)
        return {"returncode":proc.returncode,"stdout":proc.stdout[-12000:],"stderr":proc.stderr[-12000:]}

    def run_linter(self,path,target=""):
        root=self._path(path,project=True)
        try:
            import ast
            candidates=[self._path(target,project=True)] if target else [p for p in root.rglob("*.py") if p.name.casefold() != "ai_server.py" and not any(x in p.parts for x in (".git","venv","__pycache__"))][:100]
            errors=[]
            for p in candidates:
                try: ast.parse(self._read(p))
                except SyntaxError as e: errors.append({"file":str(p),"line":e.lineno,"message":e.msg})
            return {"checked":len(candidates),"syntax_errors":errors}
        except Exception as e: return {"error":str(e)}

    def git(self,path,kind,staged=False,limit=10):
        root=self._path(path,project=True)
        args={"status":["status","--short","--branch"],
              "diff":["diff"]+ (["--cached"] if staged else []) + ["--", ":(exclude)AI_Server.py"],
              "log":["log","-n",str(max(1,min(limit,50))),"--oneline"]}[kind]
        p=subprocess.run(["git","-C",str(root),*args],capture_output=True,text=True,timeout=20,shell=False)
        return {"returncode":p.returncode,"stdout":p.stdout[:20000],"stderr":p.stderr[:4000]}

    @staticmethod
    def _validate_public_url(url):
        parsed=urllib.parse.urlparse(url)
        if parsed.scheme not in ("http","https") or not parsed.hostname:
            raise ValueError("Only absolute HTTP(S) URLs are accepted.")
        if parsed.username or parsed.password:
            raise ValueError("Credentials in URLs are not accepted.")
        host=parsed.hostname.rstrip(".").lower()
        if host in {"localhost"} or host.endswith((".local",".internal")):
            raise PermissionError("Local/private service URLs are blocked.")
        try:
            addresses=[ipaddress.ip_address(host)]
        except ValueError:
            try:
                addresses=[ipaddress.ip_address(item[4][0]) for item in socket.getaddrinfo(host,None,type=socket.SOCK_STREAM)]
            except OSError as exc:
                raise ValueError("The public hostname could not be resolved.") from exc
        if not addresses or any(not address.is_global for address in addresses):
            raise PermissionError("URLs resolving to private, local, or reserved IP addresses are blocked.")
        return parsed

    def git_commit(self, path, message):
        root=self._path(path,project=True)
        if not message.strip(): raise ValueError("Commit message cannot be empty.")
        staged=subprocess.run(["git","-C",str(root),"diff","--cached","--quiet"],capture_output=True,timeout=20,shell=False)
        if staged.returncode == 0:
            return {"error":"There are no staged changes to commit. PRIME will not stage files automatically."}
        staged_names=subprocess.run(["git","-C",str(root),"diff","--cached","--name-only"],capture_output=True,text=True,timeout=20,shell=False)
        if any(Path(name).name.casefold()=="ai_server.py" for name in staged_names.stdout.splitlines()):
            raise PermissionError("Commit blocked because AI_Server.py is staged; PRIME must not include that separate project.")
        proc=subprocess.run(["git","-C",str(root),"commit","-m",message],capture_output=True,text=True,timeout=60,shell=False)
        return {"returncode":proc.returncode,"stdout":proc.stdout,"stderr":proc.stderr}

    def preview_document_index(self, path):
        root=self._path(path)
        allowed={".pdf",".docx",".xlsx",".csv",".txt",".md"}
        found=[]
        for current,dirs,names in os.walk(root):
            dirs[:]=[d for d in dirs if not d.startswith(".") and d not in {"node_modules","venv","skills"} and not is_sensitive_path(d)]
            for name in names:
                p=Path(current)/name
                if is_sensitive_path(p.name): continue
                if p.suffix.lower() in allowed: found.append(p)
                if len(found)>=1000: break
            if len(found)>=1000: break
        return {"operation":"index_documents","root":str(root),"document_count":len(found),
                "index_target":str(root/".prime_document_index.json"),
                "sample":[str(x.relative_to(root)) for x in found[:30]]}

    def index_documents(self, path):
        preview=self.preview_document_index(path)
        self._reject_external_write(preview["root"])
        root=Path(preview["root"]); allowed={".pdf",".docx",".xlsx",".csv",".txt",".md"}
        entries=[]
        for current,dirs,names in os.walk(root):
            dirs[:]=[d for d in dirs if not d.startswith(".") and d not in {"node_modules","venv", "skills"} and not is_sensitive_path(d)]
            for name in names:
                p=Path(current)/name
                if is_sensitive_path(p.name): continue
                if p.suffix.lower() not in allowed: continue
                try:
                    stat=p.stat()
                    entries.append({"path":str(p.relative_to(root)),"size_bytes":stat.st_size,
                                    "modified":datetime.fromtimestamp(stat.st_mtime,timezone.utc).isoformat()})
                except OSError: continue
                if len(entries)>=1000: break
            if len(entries)>=1000: break
        target=root/".prime_document_index.json"
        if target.exists():
            backup=self._backup_path(target)
            shutil.copy2(target,backup)
        temp=target.with_name(target.name+".tmp")
        try:
            temp.write_text(json.dumps({"root":str(root),"indexed_at":datetime.now(timezone.utc).isoformat(),
                                        "documents":entries},ensure_ascii=False,indent=2),encoding="utf-8")
            os.replace(temp,target)
        finally:
            if temp.exists(): temp.unlink()
        return {"success":True,"indexed":len(entries),"index_path":str(target)}

    def web_fetch(self, url):
        self._validate_public_url(url)
        capabilities = self

        class SafeRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                capabilities._validate_public_url(newurl)
                return super().redirect_request(req, fp, code, msg, headers, newurl)

        req = urllib.request.Request(url, headers={"User-Agent": "PRIME-Research/2.0"})
        opener = urllib.request.build_opener(SafeRedirect())
        with opener.open(req, timeout=20) as response:
            final = response.geturl()
            self._validate_public_url(final)
            raw = response.read(self.MAX_WEB_BYTES + 1)
            truncated = len(raw) > self.MAX_WEB_BYTES
            raw = raw[:self.MAX_WEB_BYTES]
            ctype = response.headers.get("Content-Type", "")

        is_html = "html" in ctype.lower() or raw.lstrip().lower().startswith(
            (b"<!doctype html", b"<html")
        )
        if is_html:
            parser = _TextExtractor()
            parser.feed(raw.decode("utf-8", errors="replace"))
            body = chr(10).join(parser.parts)
            links = []
            seen = set()
            for item in parser.links:
                href = urllib.parse.urljoin(final, html.unescape(item["url"]).strip())
                if href in seen:
                    continue
                seen.add(href)
                try:
                    self._validate_public_url(href)
                except (ValueError, PermissionError):
                    continue
                links.append({"text": item["text"][:200], "url": href})
                if len(links) >= 40:
                    break
            title = " ".join(parser.title_parts).strip()
            description = parser.description
            canonical = urllib.parse.urljoin(final, parser.canonical) if parser.canonical else final
        else:
            body = raw.decode("utf-8", errors="replace")
            links, title, description, canonical = [], "", "", final

        return {
            "url": url,
            "final_url": final,
            "canonical_url": canonical,
            "title": title[:500],
            "description": description[:1000],
            "content_type": ctype,
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "content": body[:30000],
            "links": links,
            "truncated": truncated,
        }

    def web_search(self, query, limit=8):
        if not isinstance(query, str) or not query.strip():
            raise ValueError("A non-empty web search query is required.")
        query = query.strip()
        if len(query) > 500:
            raise ValueError("Search query is too long (maximum 500 characters).")
        limit = max(1, min(int(limit), 20))
        url = "https://www.bing.com/search?" + urllib.parse.urlencode({
            "format": "rss", "q": query
        })
        capabilities = self

        class SafeRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                capabilities._validate_public_url(newurl)
                return super().redirect_request(req, fp, code, msg, headers, newurl)

        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 PRIME/2.0"})
        opener = urllib.request.build_opener(SafeRedirect())
        with opener.open(req, timeout=20) as response:
            raw = response.read(1_000_001)
        if len(raw) > 1_000_000:
            raise ValueError("Search provider response exceeded the 1 MB limit.")
        root = ET.fromstring(raw)
        results = []
        seen = set()
        for item in root.findall(".//item"):
            title = html.unescape(item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            description = html.unescape(item.findtext("description") or "").strip()
            published = (item.findtext("pubDate") or "").strip()
            if not title or not link or link in seen:
                continue
            try:
                parsed = self._validate_public_url(link)
            except (ValueError, PermissionError):
                continue
            seen.add(link)
            results.append({
                "title": title[:500],
                "url": link,
                "domain": parsed.hostname,
                "snippet": description[:2000],
                "published": published,
            })
            if len(results) >= limit:
                break
        return {
            "query": query,
            "results": results,
            "result_count": len(results),
            "provider": "Bing RSS",
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "note": "Search snippets are leads, not verified evidence. Open relevant results before relying on important claims.",
        }

    def news_search(self,query,limit=8):
        return self.web_search(query+" latest news",limit)

    def search_suggestions(self,query):
        return {"suggestions":[query,query+" overview",query+" latest developments",query+" official documentation",query+" independent analysis"]}

    def open_url(self,url): return self.web_fetch(url)
    def extract_page_content(self,url): return self.web_fetch(url)
    def follow_link(self,url): return self.web_fetch(url)
    def image_search(self, query, limit=8):
        limit = max(1, min(int(limit), 20))
        return {"query": query, "search_url": "https://www.google.com/search?tbm=isch&q=" + urllib.parse.quote_plus(query),
                "note": "Use this public image-search page to identify a suitable image source."}

    def extract_page_images(self, url, limit=20):
        self._validate_public_url(url)
        limit = max(1, min(int(limit), 50))
        class ImageExtractor(HTMLParser):
            def __init__(self):
                super().__init__(); self.images = []
            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs); candidates = []
                if tag == "img":
                    candidates.extend([attrs.get("src"), attrs.get("data-src"), attrs.get("data-original")])
                    candidates.extend(item.strip().split(" ")[0] for item in attrs.get("srcset", "").split(",") if item.strip())
                if tag == "meta" and attrs.get("property", "").lower() in {"og:image", "og:image:url"}:
                    candidates.append(attrs.get("content"))
                self.images.extend(item for item in candidates if item)
        req = urllib.request.Request(url, headers={"User-Agent": "PRIME-Web/1.0"})
        with urllib.request.urlopen(req, timeout=15) as response:
            final_url=response.geturl(); self._validate_public_url(final_url)
            content_type=response.headers.get("Content-Type",""); raw=response.read(self.MAX_WEB_BYTES+1)
        if len(raw)>self.MAX_WEB_BYTES: raise ValueError("Webpage exceeds the extraction size limit.")
        if "html" not in content_type.lower() and not raw.lstrip().lower().startswith((b"<!doctype html",b"<html")):
            raise ValueError("The supplied URL is not an HTML webpage.")
        parser=ImageExtractor(); parser.feed(raw.decode("utf-8",errors="replace"))
        results=[]; seen=set()
        for candidate in parser.images:
            image_url=urllib.parse.urljoin(final_url,html.unescape(candidate.strip()))
            if image_url in seen: continue
            seen.add(image_url)
            try: self._validate_public_url(image_url)
            except (ValueError,PermissionError): continue
            results.append({"url":image_url,"page_url":final_url})
            if len(results)>=limit: break
        return {"page_url":final_url,"images":results,"count":len(results)}

    def download_image(self, url, filename):
        self._validate_public_url(url)
        target=self._path(filename,must_exist=False); self._reject_external_write(target)
        if target.exists(): raise FileExistsError("Target already exists; image downloads never overwrite files.")
        if target.suffix.lower() not in {".jpg",".jpeg",".png",".gif",".webp",".bmp",".svg"}:
            raise ValueError("Use a supported image filename extension.")
        capabilities=self
        class SafeRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self,req,fp,code,msg,headers,newurl):
                capabilities._validate_public_url(newurl)
                return super().redirect_request(req,fp,code,msg,headers,newurl)
        req=urllib.request.Request(url,headers={"User-Agent":"PRIME-Image/1.0"})
        opener=urllib.request.build_opener(SafeRedirect())
        with opener.open(req,timeout=20) as response:
            final_url=response.geturl(); self._validate_public_url(final_url)
            content_type=response.headers.get("Content-Type","").split(";")[0].strip().lower()
            allowed={"image/jpeg","image/png","image/gif","image/webp","image/bmp","image/svg+xml"}
            if content_type not in allowed: raise ValueError("The URL did not return a supported image content type.")
            data=response.read(10_000_001)
        if not data or len(data)>10_000_000: raise ValueError("Image is empty or exceeds the 10 MB download limit.")
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as output: output.write(data)
        return {"success":True,"path":str(target),"source_url":final_url,"content_type":content_type,"size_bytes":len(data)}

    def research_report(self,question,sources):
        evidence=[]
        for url in sources[:8]:
            try:
                page=self.web_fetch(url); evidence.append({"url":page["final_url"],"excerpt":page["content"][:5000]})
            except Exception as e: evidence.append({"url":url,"error":str(e)})
        return {"question":question,"evidence":evidence,"instruction":"Synthesize only supported claims; cite URLs and flag conflicts or missing evidence."}

    def read_pdf(self,path):
        p=self._path(path)
        try:
            from pypdf import PdfReader
            reader=PdfReader(str(p))
            return {"path":str(p),"pages":[{"page":i+1,"text":(page.extract_text() or "")[:20000]} for i,page in enumerate(reader.pages)]}
        except ImportError:
            if shutil.which("pdftotext"):
                proc=subprocess.run(["pdftotext","-layout",str(p),"-"],capture_output=True,text=True,timeout=30,shell=False)
                if proc.returncode == 0:
                    return {"path":str(p),"text":proc.stdout[:100000],"extraction":"pdftotext"}
            import zlib
            raw=p.read_bytes()
            streams=[]
            for match in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", raw, re.S):
                data = match.group(1)
                prefix = raw[max(0, match.start()-300):match.start()]
                if b"FlateDecode" in prefix:
                    try: data = zlib.decompress(data)
                    except zlib.error: continue
                streams.append(data.decode("latin-1", errors="ignore"))
            extracted = []
            literal = re.compile(r"\(((?:\\.|[^\\)])*)\)\s*Tj")
            def unescape_pdf(match):
                code = match.group(1)
                return {"n": chr(10), "r": chr(13), "t": chr(9), "b": chr(8), "f": chr(12), "(": "(", ")": ")", bs: bs}.get(code, code)
            for stream in streams:
                for item in literal.findall(stream):
                    extracted.append(re.sub(r"\\([nrtbf()\\])", lambda m: unescape_pdf(m), item))
            return {"path":str(p),"pages":[{"page":1,"text":" ".join(extracted)[:20000]}],
                    "extraction":"basic PDF stream parser",
                    "warning":"Partial extraction only; complex font encodings and some compressed PDFs require pypdf or pdftotext."}

    def read_docx(self,path):
        p=self._path(path)
        with zipfile.ZipFile(p) as z:
            root=ET.fromstring(z.read("word/document.xml"))
        ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        paragraphs=["".join(t.text or "" for t in para.findall(".//w:t",ns)) for para in root.findall(".//w:p",ns)]
        tables=[]
        for table in root.findall(".//w:tbl",ns):
            tables.append([[ "".join(t.text or "" for t in cell.findall(".//w:t",ns)) for cell in row.findall("./w:tc",ns)] for row in table.findall("./w:tr",ns)])
        return {"path":str(p),"paragraphs":paragraphs,"tables":tables}

    def read_xlsx(self,path,sheet="",range=""):
        p=self._path(path)
        bounds=None
        if range:
            match=re.fullmatch(r"([A-Z]+)(\d+)(?::([A-Z]+)(\d+))?",range.upper())
            if not match: raise ValueError("Cell range must look like A1 or A1:D20.")
            def colnum(label):
                number=0
                for char in label: number=number*26+ord(char)-64
                return number
            c1,r1,c2,r2=match.groups()
            bounds=(colnum(c1),int(r1),colnum(c2 or c1),int(r2 or r1))
            if bounds[0]>bounds[2] or bounds[1]>bounds[3]:
                raise ValueError("Cell range start must not be after its end.")
        with zipfile.ZipFile(p) as z:
            names=z.namelist(); wb=ET.fromstring(z.read("xl/workbook.xml"))
            ns={"m":"http://schemas.openxmlformats.org/spreadsheetml/2006/main","r":"http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
            rel=ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
            relmap={x.attrib["Id"]:x.attrib["Target"] for x in rel}
            shared=[]
            if "xl/sharedStrings.xml" in names:
                ss=ET.fromstring(z.read("xl/sharedStrings.xml"))
                shared=["".join(t.text or "" for t in si.findall(".//m:t",ns)) for si in ss.findall("m:si",ns)]
            sheets=[]
            for item in wb.findall(".//m:sheet",ns):
                target=relmap.get(item.attrib.get("{"+ns["r"]+"}id"),"").lstrip("/")
                if not target.startswith("xl/"): target="xl/"+target
                sheets.append((item.attrib["name"],target))
            chosen=next((x for x in sheets if x[0]==sheet),None) if sheet else (sheets[0] if sheets else None)
            if sheet and chosen is None: raise ValueError("Worksheet not found: "+sheet)
            if not chosen: return {"sheets":[],"rows":[]}
            root=ET.fromstring(z.read(chosen[1])); rows=[]
            for row in root.findall(".//m:sheetData/m:row",ns):
                row_number=int(row.attrib.get("r","0"))
                if bounds and not (bounds[1] <= row_number <= bounds[3]): continue
                vals=[]
                for cell in row.findall("m:c",ns):
                    coordinate=cell.attrib.get("r","")
                    cell_match=re.fullmatch(r"([A-Z]+)(\d+)",coordinate)
                    if bounds and cell_match:
                        column=colnum(cell_match.group(1)); row_no=int(cell_match.group(2))
                        if not (bounds[0] <= column <= bounds[2] and bounds[1] <= row_no <= bounds[3]): continue
                    v=cell.find("m:v",ns); value=v.text if v is not None else ""
                    if cell.attrib.get("t")=="s" and value: value=shared[int(value)]
                    elif cell.attrib.get("t")=="inlineStr":
                        value="".join(t.text or "" for t in cell.findall(".//m:t",ns))
                    vals.append({"cell":coordinate,"value":value})
                if vals: rows.append(vals)
        return {"path":str(p),"sheets":[x[0] for x in sheets],"selected_sheet":chosen[0],
                "range":range or None,"rows":rows[:500]}

    def analyze_csv(self,path,question=""):
        import statistics
        p=self._path(path)
        with p.open(encoding="utf-8-sig",newline="") as f:
            reader=csv.DictReader(f); rows=list(reader)[:10000]
        cols=reader.fieldnames or []
        summary={}
        for column in cols:
            values=[r.get(column) for r in rows]
            present=[v for v in values if v not in (None,"")]
            numeric=[]
            for value in present:
                try: numeric.append(float(value))
                except (TypeError,ValueError): pass
            stats={"non_empty":len(present),"missing":len(rows)-len(present),
                   "sample":present[0] if present else None}
            if numeric:
                stats.update({"numeric_count":len(numeric),"min":min(numeric),"max":max(numeric),
                              "mean":statistics.fmean(numeric),"median":statistics.median(numeric)})
            summary[column]=stats
        return {"path":str(p),"columns":cols,"rows_sampled":len(rows),
                "columns_summary":summary,"question":question}

    def extract_document_data(self,path,fields):
        suffix=str(path).lower()
        result=(self.read_docx(path) if suffix.endswith(".docx") else
                self.read_pdf(path) if suffix.endswith(".pdf") else
                self.read_xlsx(path) if suffix.endswith(".xlsx") else
                self.analyze_csv(path) if suffix.endswith(".csv") else
                {"path":str(self._path(path)),"content":self._read(self._path(path))})
        text=json.dumps(result,ensure_ascii=False)
        return {"requested_fields":fields,"source_excerpt":text[:25000],"note":"Extracted source data only; requested field values must be verified against this content."}

    def summarize_document(self,path,focus=""):
        suffix=Path(path).suffix.lower()
        data=(self.read_docx(path) if suffix==".docx" else
              self.read_pdf(path) if suffix==".pdf" else
              self.analyze_csv(path) if suffix==".csv" else
              self.read_xlsx(path) if suffix==".xlsx" else
              {"path":str(self._path(path)),"content":self._read(self._path(path))})
        return {"focus":focus,"document":data}

    def create_document(self,path,format,content):
        p=self._path(path,must_exist=False)
        self._reject_external_write(p)
        if p.exists(): raise FileExistsError("Target exists; overwrite is not implicit.")
        p.parent.mkdir(parents=True,exist_ok=True)
        if format in ("txt","md"):
            with p.open("x",encoding="utf-8") as f: f.write(content)
        elif format in ("docx","pdf"):
            from capabilities.document_writer import write_docx, write_pdf
            (write_docx if format == "docx" else write_pdf)(p,content)
        else:
            raise ValueError("Supported output formats are TXT, Markdown, DOCX and PDF.")
        return {"success":True,"path":str(p),"format":format,"bytes":p.stat().st_size}

    def system_info(self):
        memory={}
        if os.name=="nt":
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_=[("dwLength",ctypes.c_ulong),("dwMemoryLoad",ctypes.c_ulong),
                          ("ullTotalPhys",ctypes.c_ulonglong),("ullAvailPhys",ctypes.c_ulonglong),
                          ("ullTotalPageFile",ctypes.c_ulonglong),("ullAvailPageFile",ctypes.c_ulonglong),
                          ("ullTotalVirtual",ctypes.c_ulonglong),("ullAvailVirtual",ctypes.c_ulonglong),
                          ("ullAvailExtendedVirtual",ctypes.c_ulonglong)]
            status=MEMORYSTATUSEX(); status.dwLength=ctypes.sizeof(status)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                memory={"total_bytes":status.ullTotalPhys,"available_bytes":status.ullAvailPhys,
                        "used_percent":status.dwMemoryLoad}
        else:
            try:
                page=os.sysconf("SC_PAGE_SIZE")
                total=os.sysconf("SC_PHYS_PAGES")*page
                available=os.sysconf("SC_AVPHYS_PAGES")*page
                memory={"total_bytes":total,"available_bytes":available,
                        "used_percent":round((total-available)*100/total,1)}
            except (ValueError,OSError,AttributeError): pass
        return {"os":platform.platform(),"python":sys.version.split()[0],"machine":platform.machine(),"processor":platform.processor(),
                "cpu_count":os.cpu_count(),"memory":memory,"hostname":socket.gethostname(),"cwd":os.getcwd()}

    def disk_usage(self,path="."):
        p=Path(path).expanduser().resolve(strict=True)
        u=shutil.disk_usage(p)
        return {"path":str(p),"total":u.total,"used":u.used,"free":u.free}

    def list_processes(self):
        if os.name=="nt":
            p=subprocess.run(["tasklist","/FO","CSV","/NH"],capture_output=True,text=True,timeout=15,shell=False)
            return {"returncode":p.returncode,"processes":list(csv.reader(p.stdout.splitlines()))[:100]}
        p=subprocess.run(["ps","-eo","pid,comm,%cpu,%mem","--sort=-%cpu"],capture_output=True,text=True,timeout=15,shell=False)
        return {"processes":p.stdout.splitlines()[:101]}

    def inspect_process(self,pid):
        if os.name=="nt":
            p=subprocess.run(["tasklist","/FI",f"PID eq {int(pid)}","/FO","CSV"],capture_output=True,text=True,timeout=10,shell=False)
        else:
            p=subprocess.run(["ps","-p",str(int(pid)),"-o","pid,ppid,comm,%cpu,%mem,etime"],capture_output=True,text=True,timeout=10,shell=False)
        return {"pid":pid,"stdout":p.stdout,"stderr":p.stderr}

    def network_status(self):
        host=socket.gethostname()
        try: addresses=sorted({x[4][0] for x in socket.getaddrinfo(host,None)})
        except OSError: addresses=[]
        return {"hostname":host,"addresses":addresses}

    def gpu_status(self):
        if shutil.which("nvidia-smi"):
            p=subprocess.run(["nvidia-smi","--query-gpu=name,utilization.gpu,memory.used,memory.total","--format=csv,noheader"],capture_output=True,text=True,timeout=10,shell=False)
            return {"available":p.returncode==0,"details":p.stdout.strip(),"error":p.stderr.strip()}
        return {"available":False,"note":"nvidia-smi is not installed or NVIDIA GPU telemetry is unavailable."}

    def service_status(self,service):
        if os.name=="nt":
            p=subprocess.run(["sc","query",service],capture_output=True,text=True,timeout=10,shell=False)
        else:
            p=subprocess.run(["systemctl","is-active",service],capture_output=True,text=True,timeout=10,shell=False)
        return {"service":service,"returncode":p.returncode,"output":p.stdout.strip(),"error":p.stderr.strip()}

    def launch_application(self,app_id):
        # Deliberately limited to opening an explicitly named executable via OS launcher.
        if not re.fullmatch(r"[A-Za-z0-9_. -]{1,80}",app_id): raise ValueError("Invalid application identifier.")
        if os.name=="nt":
            os.startfile(app_id)
        else:
            subprocess.Popen(["xdg-open",app_id],start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        return {"launched":True,"application":app_id}

    def terminal_run(self,command_id,arguments=None,working_directory="."):
        if command_id not in self.ALLOWED_COMMANDS: raise PermissionError("Command is not in PRIME\\\\\\\'s fixed safe allowlist.")
        args=arguments or []
        if not isinstance(args,list) or any(not isinstance(x,str) for x in args): raise ValueError("Arguments must be strings.")
        cwd=self._path(working_directory,project=True)
        if command_id=="python_version": cmd=[sys.executable,"--version"]
        elif command_id=="git_status": cmd=["git","status","--short","--branch"]
        elif command_id=="git_diff": cmd=["git","diff","--",":(exclude)AI_Server.py"]
        else: return {"entries":sorted(x.name for x in cwd.iterdir() if x.name.casefold()!="ai_server.py" and not is_sensitive_path(x.name))[:200]}
        p=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True,timeout=30,shell=False)
        return {"command":cmd,"returncode":p.returncode,"stdout":p.stdout[:10000],"stderr":p.stderr[:5000]}

