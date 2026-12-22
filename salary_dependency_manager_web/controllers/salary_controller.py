import csv
import io
from models.position import Position
from models.dependency import Dependency
from utils.validation import validate_formula, validate_level


class SalaryController:
    def __init__(self):
        self.positions = {}
        self.dependencies = []

    def add_position(self, name, base_salary=0, bonus=0):
        if name in self.positions:
            raise ValueError(f"A position named {name} already exists")
        self.positions[name] = Position(name, base_salary, bonus)

    def remove_position(self, name):
        if name in self.positions:
            del self.positions[name]
            self.dependencies = [
                d for d in self.dependencies
                if d.from_position != name and d.to_position != name
            ]
        else:
            raise ValueError(f"Position {name} not found")

    def add_dependency(self, from_position, from_level, to_position, to_level, formula_salary, formula_bonus):
        if not (from_position in self.positions and to_position in self.positions):
            raise ValueError(f"One of the positions does not exist: {from_position} or {to_position}")

        if not (1 <= from_level <= 4 and 1 <= to_level <= 4):
            raise ValueError(f"Levels must be between 1 and 4. Entered: {from_level}, {to_level}")

        for formula, msg in [(formula_salary, "salary"), (formula_bonus, "bonus")]:
            valid, error_msg = validate_formula(formula)
            if not valid:
                raise ValueError(f"Invalid {msg} formula: {error_msg}")

        existing_dependency = next(
            (dep for dep in self.dependencies if dep.to_position == to_position and dep.to_level == to_level),
            None
        )

        if existing_dependency:
            existing_dependency.from_position = from_position
            existing_dependency.from_level = from_level
            existing_dependency.formula_salary = formula_salary
            existing_dependency.formula_bonus = formula_bonus
        else:
            new_dependency = Dependency(from_position, from_level, to_position, to_level, formula_salary, formula_bonus)
            self.dependencies.append(new_dependency)

    def remove_dependency(self, to_position, to_level):
        """Remove any dependency targeting the specified position and level."""
        self.dependencies = [
            dep for dep in self.dependencies
            if not (dep.to_position == to_position and dep.to_level == to_level)
        ]

    def calculate_salaries(self):
        for _ in range(10):
            for dep in self.dependencies:
                if dep.from_position not in self.positions or dep.to_position not in self.positions:
                    continue

                from_data = self.positions[dep.from_position].get_salary_data(dep.from_level - 1)
                to_data = self.positions[dep.to_position].get_salary_data(dep.to_level - 1)

                salary_data = {
                    'S': from_data['base_salary'],
                    'B': from_data['bonus']
                }

                try:
                    new_salary = eval(dep.formula_salary, {"__builtins__": {}}, salary_data)
                    new_bonus = eval(dep.formula_bonus, {"__builtins__": {}}, salary_data)
                except Exception:
                    new_salary = 0
                    new_bonus = 0

                to_data['base_salary'] = new_salary
                to_data['bonus'] = new_bonus

        if hasattr(self, 'main_view') and self.main_view is not None:
            self.main_view.update_tree()

    def get_position_data(self, name):
        if name not in self.positions:
            raise ValueError(f"Position {name} not found")
        return self.positions[name]

    def _write_csv(self, stream):
        fieldnames = [
            "Position",
            "Level",
            "Base Salary",
            "Bonus",
            "Total",
            "Source Position",
            "Source Level",
            "Salary Formula",
            "Bonus Formula",
        ]
        writer = csv.writer(stream)
        writer.writerow(fieldnames)
        for name, position in self.positions.items():
            for level in range(4):
                level_data = position.get_salary_data(level)
                total = level_data["base_salary"] + level_data["bonus"]
                writer.writerow([
                    name,
                    level + 1,
                    level_data["base_salary"],
                    level_data["bonus"],
                    total,
                    level_data["from_position"] if level_data["from_position"] is not None else "",
                    level_data["from_level"] if level_data["from_level"] is not None else "",
                    level_data["formula_salary"],
                    level_data["formula_bonus"],
                ])

    def export_csv_text(self):
        """Return CSV export content as a UTF-8 string."""
        buffer = io.StringIO()
        self._write_csv(buffer)
        return buffer.getvalue()

    def save_to_csv(self, file_path):
        """Export all positions, level salaries, and dependency rules to a CSV file."""
        with open(file_path, mode="w", newline="", encoding="utf-8") as csv_file:
            self._write_csv(csv_file)

    @staticmethod
    def _parse_number(raw_value, field_name):
        text = str(raw_value).strip()
        try:
            return int(text)
        except ValueError:
            try:
                return float(text)
            except ValueError:
                raise ValueError(f"Invalid numeric value for {field_name}: {raw_value!r}")

    def _load_from_reader(self, reader):
        required_columns = {
            "Position",
            "Level",
            "Base Salary",
            "Bonus",
            "Source Position",
            "Source Level",
            "Salary Formula",
            "Bonus Formula",
        }
        if not reader.fieldnames or not required_columns.issubset(set(reader.fieldnames)):
            raise ValueError("CSV file is missing required columns.")

        parsed_rows = []
        seen_entries = set()
        new_positions = {}

        for row in reader:
            name = (row.get("Position") or "").strip()
            if not name:
                raise ValueError("CSV row contains an empty Position name.")

            try:
                level = int((row.get("Level") or "").strip())
            except ValueError:
                raise ValueError(f"Invalid Level for position {name}: {row.get('Level')!r}")

            if not validate_level(level):
                raise ValueError(f"Level must be between 1 and 4 for position {name}: {level}")

            if (name, level) in seen_entries:
                raise ValueError(f"Duplicate entry for position {name}, level {level}")
            seen_entries.add((name, level))

            base_salary = self._parse_number(row.get("Base Salary", ""), "Base Salary")
            bonus = self._parse_number(row.get("Bonus", ""), "Bonus")

            raw_from_pos = (row.get("Source Position") or "").strip()
            from_position = None if raw_from_pos in ("", "-") else raw_from_pos

            raw_from_lvl = (row.get("Source Level") or "").strip()
            if raw_from_lvl in ("", "-"):
                from_level = None
            else:
                try:
                    from_level = int(raw_from_lvl)
                except ValueError:
                    raise ValueError(f"Invalid Source Level for {name} level {level}: {raw_from_lvl!r}")
                if not validate_level(from_level):
                    raise ValueError(f"Source Level must be between 1 and 4 for {name} level {level}: {from_level}")

            if (from_position is None) != (from_level is None):
                raise ValueError(f"Incomplete dependency source for {name} level {level}")

            formula_salary = (row.get("Salary Formula") or "").strip()
            formula_bonus = (row.get("Bonus Formula") or "").strip()

            for formula, label in [(formula_salary, "salary"), (formula_bonus, "bonus")]:
                if formula:
                    valid, error_msg = validate_formula(formula)
                    if not valid:
                        raise ValueError(f"Invalid {label} formula for {name} level {level}: {error_msg}")
                elif from_position is not None:
                    raise ValueError(f"Missing {label} formula for dependent {name} level {level}")

            if name not in new_positions:
                new_positions[name] = Position(name)

            parsed_rows.append((
                name, level, base_salary, bonus,
                from_position, from_level, formula_salary, formula_bonus
            ))

        for name, _, _, _, from_position, _, _, _ in parsed_rows:
            if from_position is not None and from_position not in new_positions:
                raise ValueError(f"Source position '{from_position}' referenced by '{name}' does not exist in CSV.")

        self.positions = new_positions
        self.dependencies = []

        for name, level, base_salary, bonus, from_position, from_level, formula_salary, formula_bonus in parsed_rows:
            pos = self.positions[name]
            pos.set_base_salary(level - 1, base_salary)
            pos.set_bonus(level - 1, bonus)
            pos.set_dependency(level, from_position, from_level, formula_salary, formula_bonus)
            if from_position is not None and from_level is not None:
                self.add_dependency(from_position, from_level, name, level, formula_salary, formula_bonus)

    def load_from_csv_text(self, csv_text):
        """Load positions, level salaries, and dependency rules from CSV text."""
        reader = csv.DictReader(io.StringIO(csv_text, newline=""))
        self._load_from_reader(reader)

    def load_from_csv(self, file_path):
        """Load positions, level salaries, and dependency rules from a CSV file."""
        with open(file_path, mode="r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            self._load_from_reader(reader)

    def __repr__(self):
        return f"SalaryController(Positions: {list(self.positions.keys())}, Dependencies: {len(self.dependencies)})"
