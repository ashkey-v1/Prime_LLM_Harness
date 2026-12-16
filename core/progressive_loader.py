"""Model-directed capability discovery for PRIME.

The model starts with one small routing tool. It requests only the capability
groups needed for the current task; registered handlers and permission checks
remain the source of truth.
"""
from copy import deepcopy
from core.tool_catalog import get_tool


REQUEST_CAPABILITIES_TOOL = {
    "type": "function",
    "function": {
        "name": "request_capabilities",
        "description": (
            "Load tools only when the task needs them. For one current fact, a focused quick lookup is enough; broad page extraction, link-following and research reports are only for an explicitly requested deep-research task. Choose one or more groups: "
            "workspace, coding, web, documents, system, integrations, skills, memory. "
            "Do not request groups speculatively; ordinary questions need no tools."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "groups": {
                    "type": "array",
                    "items": {
                        "type": "string",
                        "enum": ["workspace", "coding", "web", "documents",
                                 "system", "integrations", "skills", "memory"]
                    },
                    "description": "Only the capability groups required for the next step."
                },
                "reason": {
                    "type": "string",
                    "description": "Brief user-facing reason these capabilities are needed."
                }
            },
            "required": ["groups"],
            "additionalProperties": False
        }
    }
}


class ProgressiveLoader:
    GROUP_PHASES = {
        "workspace": {"workspace"},
        "coding": {"coding"},
        "web": {"web_research"},
        "documents": {"documents"},
        "system": {"system"},
    }
    GROUP_NAMES = {
        "integrations": {"gmail_status", "gmail_search", "gmail_read",
                         "gmail_create_draft", "gmail_send_email",
                         "calendar_status", "calendar_list_events",
                         "calendar_create_event", "drive_status", "drive_search", "drive_read",
                         "drive_create_file", "drive_update_file", "drive_trash_file",
                         "telegram_status", "telegram_get_updates", "telegram_send_message"},
        "skills": {"discover_skills", "load_skill", "read_skill_reference",
                   "propose_skill_improvement"},
        "memory": {"remember", "search_memory", "search_knowledge", "index_knowledge"},
    }
    VALID_GROUPS = frozenset(set(GROUP_PHASES) | set(GROUP_NAMES))
    SPECIAL_NAMES = frozenset(name for names in GROUP_NAMES.values() for name in names)

    # Frequently used, low-risk tools are available immediately. Specialized
    # capabilities remain on-demand so the model does not receive the full catalogue.
    CORE_TOOL_NAMES = frozenset({
        # Memory and skills are always visible to the model.
        "remember", "search_memory", "search_knowledge",
        "discover_skills", "load_skill", "read_skill_reference",
        # Common workspace and coding operations are direct tools; no routing
        # round-trip is needed for ordinary file edits or code inspection.
        "list_directory", "read_file", "search_files", "get_file_info",
        "create_file", "create_directory", "edit_file",
        "replace_in_file", "append_file",
        "read_project_file", "search_code", "read_symbol",
        "propose_patch", "apply_patch", "run_tests",
    })

    def __init__(self, registry):
        self.registry = registry

    def initial_tools(self):
        """Expose the small core directly, plus the router for specialized tools."""
        return (
            [deepcopy(REQUEST_CAPABILITIES_TOOL)]
            + self.registry.available(self.CORE_TOOL_NAMES)
        )

    def expand(self, current_names, groups):
        """Return newly exposed schemas for validated capability groups."""
        if not isinstance(groups, list) or any(not isinstance(g, str) for g in groups):
            return {"error": "groups must be a list of capability group names",
                    "error_type": "invalid_arguments"}
        unknown = sorted(set(groups) - self.VALID_GROUPS)
        if unknown:
            return {"error": "Unknown capability groups: " + ", ".join(unknown),
                    "error_type": "invalid_arguments"}

        selected = set(current_names)
        available = set(self.registry.names())
        for group in set(groups):
            selected.update(self.GROUP_NAMES.get(group, set()))
            phases = self.GROUP_PHASES.get(group, set())
            for name in available:
                definition = get_tool(name)
                if (definition and definition.get("phase") in phases
                        and name not in self.SPECIAL_NAMES):
                    selected.add(name)

        selected &= available
        newly_added = selected - set(current_names)
        schemas = self.registry.available(newly_added)
        return {
            "groups_loaded": sorted(set(groups)),
            "tools_added": [item["function"]["name"] for item in schemas],
            "tools": schemas,
        }

    def select(self, task=None):
        """Compatibility alias: start with the minimal router, never keyword-match."""
        return self.initial_tools()
