# PRIME V2 Skills

## Design

PRIME's skill system is model-directed and progressively loaded. The harness does not infer skills from keywords or force a skill on simple requests.

- `skills/INDEX.md` is always available in the system context. It contains only the eight skill IDs and one-line descriptions.
- The model calls the native `skill` tool with `operation=load` to receive the selected skill's complete `SKILL.md` operating manual and resource map.
- The model calls `skill` with `operation=read` to list one skill-relative directory or read one mapped text file.
- Specialist packages can have their own `SKILL.md`, workflows, references, examples, templates, tests, assets and scripts.
- The model asks the user when a material choice is unresolved; it proceeds when the request already specifies the choice or delegates it.

## Runtime guarantees

`skill_runtime.py` is read-only. It validates skill IDs against the index, resolves paths inside the selected skill directory, rejects traversal and symlink escapes, limits file size, and permits only known text formats. Directory listing is non-recursive. Binary assets are not returned as text; their paths can be used by other suitable tools.

Skill text is guidance, not authorization. System/user instructions and tool permissions always take priority.

## Migrated library

The eight active V1 skill packages were copied into V2. Existing specialist material was retained. Each top-level skill has one canonical `SKILL.md` that combines the former `QUICKSTART.md` guidance, the existing operating workflow and a resource map. V1 was not modified.

Archived V1 AI/ML and Electronics & IoT packages were not activated or copied into the eight-skill V2 catalogue.

## Test

Run:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
