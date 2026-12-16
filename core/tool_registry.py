"""Runtime registry: only validated handlers can be exposed to the model."""
from copy import deepcopy


def _validate(schema, value, path="arguments"):
    errors = []
    expected = schema.get("type")
    valid = {
        "object": lambda v: isinstance(v, dict),
        "array": lambda v: isinstance(v, list),
        "string": lambda v: isinstance(v, str),
        "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
        "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
        "boolean": lambda v: isinstance(v, bool),
    }
    if expected in valid and not valid[expected](value):
        return [f"{path} must be {expected}"]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path} must be one of {schema['enum']}")
    if expected == "object":
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}.{key} is required")
        if schema.get("additionalProperties") is False:
            for key in value.keys() - props.keys():
                errors.append(f"{path}.{key} is not allowed")
        for key, item in value.items():
            if key in props:
                errors.extend(_validate(props[key], item, f"{path}.{key}"))
    if expected == "array":
        for index, item in enumerate(value):
            errors.extend(_validate(schema.get("items", {}), item, f"{path}[{index}]"))
    if expected in {"integer", "number"}:
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path} must be >= {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path} must be <= {schema['maximum']}")
    return errors


class ToolRegistry:
    def __init__(self):
        self._tools = {}
        self._handlers = {}

    def register(self, definition, handler):
        if not callable(handler):
            raise TypeError("A registered tool requires a callable handler.")
        fn = definition.get("schema", {}).get("function", {})
        name = fn.get("name")
        parameters = fn.get("parameters")
        if not name or not isinstance(parameters, dict):
            raise ValueError("Tool definition is missing a name or parameter schema.")
        if name in self._tools:
            raise ValueError(f"Tool already registered: {name}")
        self._tools[name] = deepcopy(definition)
        self._handlers[name] = handler

    def available(self, names=None):
        selected = set(names) if names is not None else set(self._tools)
        return [deepcopy(item["schema"]) for name, item in self._tools.items()
                if name in selected]

    def execute(self, name, arguments):
        if name not in self._tools:
            return {"error": f"Tool is not registered or implemented: {name}",
                    "error_type": "unavailable"}
        if not isinstance(arguments, dict):
            return {"error": "Tool arguments must be a JSON object.",
                    "error_type": "invalid_arguments"}
        schema = self._tools[name]["schema"]["function"]["parameters"]
        errors = _validate(schema, arguments)
        if errors:
            return {"error": "; ".join(errors), "error_type": "invalid_arguments"}
        return self._handlers[name](**arguments)

    def names(self):
        return tuple(self._tools)
