"""Registers implemented PRIME capability handlers; never exposes planned placeholders."""
from core.tool_catalog import get_tool, mark_implemented
from capabilities.desktop_tools import list_windows, capture_screen, terminate_process


def register_capabilities(registry, capabilities):
    handlers = {
        # Workspace inspection
        "search_files": capabilities.search_files,
        "get_file_info": capabilities.get_file_info,
        "find_duplicates": capabilities.find_duplicates,
        "compare_files": capabilities.compare_files,
        "request_path_access": capabilities.request_path_access,
        # Workspace mutations (runtime prompts and previews before dispatch)
        "create_file": lambda path, content: capabilities.mutate("create_file", {"path": path, "content": content}),
        "create_directory": lambda path: capabilities.mutate("create_directory", {"path": path}),
        "edit_file": lambda path, content: capabilities.mutate("edit_file", {"path": path, "content": content}),
        "replace_in_file": lambda path, old_text, new_text: capabilities.mutate("replace_in_file", {"path": path, "old_text": old_text, "new_text": new_text}),
        "append_file": lambda path, content: capabilities.mutate("append_file", {"path": path, "content": content}),
        "move_file": lambda source, destination: capabilities.mutate("move_file", {"source": source, "destination": destination}),
        "copy_file": lambda source, destination: capabilities.mutate("copy_file", {"source": source, "destination": destination}),
        "delete_file": lambda path: capabilities.mutate("delete_file", {"path": path}),
        # On-demand web access: search, open, extract only
        "web_search": capabilities.web_search,
        "image_search": capabilities.image_search,
        "open_url": capabilities.open_url,
        "extract_page_content": capabilities.extract_page_content,
        "extract_page_images": capabilities.extract_page_images,
        "download_image": capabilities.download_image,
        # Coding inspection and verification
        "read_project_file": capabilities.read_project_file,
        "inspect_project": capabilities.inspect_project,
        "search_code": capabilities.search_code,
        "read_symbol": capabilities.read_symbol,
        "analyze_code": capabilities.analyze_code,
        "propose_patch": capabilities.propose_patch,
        "apply_patch": lambda patch_id: capabilities.mutate("apply_patch", {"patch_id": patch_id}),
        "run_tests": capabilities.run_tests,
        "run_linter": capabilities.run_linter,
        "git_status": lambda path: capabilities.git(path, "status"),
        "git_diff": lambda path, staged=False: capabilities.git(path, "diff", staged=staged),
        "git_log": lambda path, limit=10: capabilities.git(path, "log", limit=limit),
        "git_commit": capabilities.git_commit,
        # Documents and data
        "read_pdf": capabilities.read_pdf,
        "read_docx": capabilities.read_docx,
        "read_xlsx": capabilities.read_xlsx,
        "create_document": capabilities.create_document,
        "edit_document": capabilities.edit_document,
        "extract_document_data": capabilities.extract_document_data,
        "summarize_document": capabilities.summarize_document,
        "index_documents": capabilities.index_documents,
        "analyze_csv": capabilities.analyze_csv,
        # System inspection
        "system_info": capabilities.system_info,
        "disk_usage": capabilities.disk_usage,
        "list_processes": capabilities.list_processes,
        "inspect_process": capabilities.inspect_process,
        "service_status": capabilities.service_status,
        "network_status": capabilities.network_status,
        "gpu_status": capabilities.gpu_status,
        "terminal_run": capabilities.terminal_run,
        "launch_application": capabilities.launch_application,
        "list_windows": list_windows,
        "capture_screen": lambda: capture_screen(capabilities.workspace),
        "terminate_process": terminate_process,
    }
    registered = []
    for name, handler in handlers.items():
        definition = get_tool(name)
        if definition is None:
            raise RuntimeError("Missing catalog definition: " + name)
        definition["implemented"] = True
        registry.register(definition, handler)
        registered.append(name)
    mark_implemented(registered)
    return registered
