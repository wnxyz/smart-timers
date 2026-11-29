"""Normalize legacy and current sensor trigger settings."""

def sensor_entities(rule):
    """Return unique binary sensor entity IDs, accepting the legacy scalar."""
    raw = rule.get("entities", rule.get("entity", []))
    if isinstance(raw, str):
        raw = [raw]
    if not isinstance(raw, (list, tuple)):
        return []
    return list(dict.fromkeys(x for x in raw if isinstance(x, str) and x.startswith("binary_sensor.") and len(x) > len("binary_sensor.")))
