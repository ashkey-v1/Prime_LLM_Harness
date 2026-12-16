"""Fail-closed terminal boundary. Arbitrary shell execution is not available."""
class ControlledTerminal:
    PROHIBITED_COMMAND_IDS = {
        "change_system_settings", "modify_system_settings",
        "delete_system_file", "delete_system_files",
        "edit_registry", "modify_os_configuration",
    }

    def __init__(self, permission_manager):
        self.permission_manager = permission_manager

    def execute(self, command_id, arguments=None, working_directory=None):
        normalized = str(command_id or "").strip().lower()
        if normalized in self.PROHIBITED_COMMAND_IDS:
            return {
                "error": "This operation is permanently prohibited by PRIME policy.",
                "error_type": "deny",
            }
        # No command allowlist or isolated runner has been enabled yet.
        # Fail closed: this method never invokes a shell or subprocess.
        return {
            "error": "Controlled terminal is not enabled yet. No command was executed.",
            "error_type": "disabled",
            "command_id": normalized,
        }
