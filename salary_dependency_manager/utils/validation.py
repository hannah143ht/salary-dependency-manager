import re

def validate_formula(formula):
    """
    Validates the formula, allowing only variables S, B and mathematical operations.
    """
    allowed_chars = re.compile(r'^[0-9+\-*/(). SB]*$')
    if not allowed_chars.match(formula.replace(' ', '')):
        return False, "The formula contains invalid characters."

    try:
        # Check whether the formula can be evaluated safely
        eval(formula, {"S": 1, "B": 1})
    except Exception as e:
        return False, f"Formula error: {e}"

    return True, "The formula is valid."

def validate_level(level):
    """
    Checks whether the level is in the range 1–4.
    """
    if 1 <= level <= 4:
        return True
    return False

def validate_position_name(name):
    """
    Checks whether the position name is valid (not empty and contains no special characters).
    """
    if not name or not re.match(r'^[A-Za-zА-Яа-яІіЇїЄєҐґ0-9_ ]+$', name):
        return False, "Invalid position name. Only letters, digits, spaces and underscores are allowed."
    return True, "The name is valid."

def validate_dependency(from_position, to_position, from_level, to_level):
    """
    Validates the dependency.
    """
    if from_position == to_position and from_level == to_level:
        return False, "A position and level cannot depend on themselves."
    return True, "The dependency is valid."

if __name__ == '__main__':
    # Simple tests
    print(validate_formula("S * 1.1 + B * 0.5"))
    print(validate_level(3))
    print(validate_position_name("Manager_2024"))
    print(validate_dependency("Pos1", "Pos2", 1, 2))