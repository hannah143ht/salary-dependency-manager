import re


def validate_formula(formula):
    """Validates the formula, allowing only variables S, B and mathematical operations."""
    if not formula or not formula.strip():
        return False, "Formula cannot be empty."

    allowed_chars = re.compile(r'^[0-9+\-*/(). SB]*$')
    if not allowed_chars.match(formula.replace(' ', '')):
        return False, "The formula contains invalid characters."

    try:
        eval(formula, {"__builtins__": {}}, {"S": 1, "B": 1})
    except Exception as e:
        return False, f"Formula error: {e}"

    return True, "The formula is valid."


def validate_level(level):
    """Checks whether the level is in the range 1-4."""
    return 1 <= level <= 4


def validate_position_name(name):
    """Checks whether the position name is valid (letters, digits, spaces, underscores)."""
    if not name or not re.match(r'^[\w ]+$', name, re.UNICODE):
        return False, "Invalid position name. Only letters, digits, spaces and underscores are allowed."
    return True, "The name is valid."


def validate_dependency(from_position, to_position, from_level, to_level):
    """Validates the dependency."""
    if from_position == to_position and from_level == to_level:
        return False, "A position and level cannot depend on themselves."
    return True, "The dependency is valid."
