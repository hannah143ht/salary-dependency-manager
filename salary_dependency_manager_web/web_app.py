from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from controllers.salary_controller import SalaryController
from utils.validation import validate_formula, validate_level, validate_position_name

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


def init_default_positions(ctrl: SalaryController) -> None:
    """Populate initial Leader and Manager positions with sample level dependencies."""
    ctrl.add_position("Leader")
    ctrl.add_position("Manager")

    default_rules = [
        ("Leader", 1, "Leader", 1, "2000", "300"),
        ("Leader", 2, "Leader", 1, "S + 500", "B + 100"),
        ("Leader", 3, "Leader", 2, "S + 500", "B + 100"),
        ("Leader", 4, "Leader", 3, "S + 500", "B + 100"),
        ("Manager", 1, "Leader", 4, "S * 1.2", "B + 200"),
        ("Manager", 2, "Manager", 1, "S + 500", "B + 150"),
        ("Manager", 3, "Manager", 2, "S + 500", "B + 150"),
        ("Manager", 4, "Manager", 3, "S + 1000", "B + 300"),
    ]

    for to_pos, to_lvl, from_pos, from_lvl, f_salary, f_bonus in default_rules:
        ctrl.positions[to_pos].set_dependency(to_lvl, from_pos, from_lvl, f_salary, f_bonus)
        ctrl.add_dependency(from_pos, from_lvl, to_pos, to_lvl, f_salary, f_bonus)

    ctrl.calculate_salaries()


app = FastAPI(title="Salary Dependency Manager Web", version="1.0.0")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

controller = SalaryController()
init_default_positions(controller)


class PositionCreate(BaseModel):
    name: str


class LevelRule(BaseModel):
    level: int
    from_position: Optional[str] = None
    from_level: Optional[int] = None
    formula_salary: str = "S"
    formula_bonus: str = "B"


class RulesUpdate(BaseModel):
    rules: List[LevelRule]


@app.get("/", response_class=HTMLResponse)
def index():
    return (STATIC_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/api/positions")
def list_positions():
    positions_payload = []
    for name, pos in controller.positions.items():
        levels = []
        for idx in range(4):
            d = pos.get_salary_data(idx)
            levels.append({
                "level": idx + 1,
                "base_salary": d["base_salary"],
                "bonus": d["bonus"],
                "total": d["base_salary"] + d["bonus"],
                "from_position": d["from_position"],
                "from_level": d["from_level"],
                "formula_salary": d["formula_salary"],
                "formula_bonus": d["formula_bonus"],
            })
        positions_payload.append({"name": name, "levels": levels})
    return {"positions": positions_payload}


@app.post("/api/positions", status_code=201)
def create_position(payload: PositionCreate):
    name = payload.name.strip()
    valid, msg = validate_position_name(name)
    if not valid:
        raise HTTPException(status_code=400, detail=msg)
    try:
        controller.add_position(name)
        return {"message": f"Position '{name}' added."}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/positions/{name}")
def delete_position(name: str):
    try:
        controller.remove_position(name)
        controller.calculate_salaries()
        return {"message": f"Position '{name}' deleted."}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.put("/api/positions/{name}/rules")
def update_rules(name: str, payload: RulesUpdate):
    try:
        pos = controller.get_position_data(name)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    validated_rules = []
    for rule in payload.rules:
        if not validate_level(rule.level):
            raise HTTPException(status_code=400, detail=f"Level must be between 1 and 4 (got {rule.level}).")

        raw_from_pos = (rule.from_position or "").strip()
        from_position = None if raw_from_pos in ("", "-") else raw_from_pos
        from_level = rule.from_level

        if (from_position is None) != (from_level is None):
            raise HTTPException(
                status_code=400,
                detail=f"Level {rule.level}: Both Source position and Source level must be selected together."
            )

        if from_position is not None:
            if from_position not in controller.positions:
                raise HTTPException(status_code=400, detail=f"Source position '{from_position}' does not exist.")
            if not validate_level(from_level):
                raise HTTPException(status_code=400, detail=f"Source level must be between 1 and 4 (got {from_level}).")

        formula_salary = rule.formula_salary.strip()
        formula_bonus = rule.formula_bonus.strip()

        for formula, label in [(formula_salary, "salary"), (formula_bonus, "bonus")]:
            valid, err = validate_formula(formula)
            if not valid:
                raise HTTPException(status_code=400, detail=f"Level {rule.level} {label} formula: {err}")

        validated_rules.append((rule.level, from_position, from_level, formula_salary, formula_bonus))

    for to_level, from_position, from_level, formula_salary, formula_bonus in validated_rules:
        pos.set_dependency(to_level, from_position, from_level, formula_salary, formula_bonus)
        if from_position and from_level:
            controller.add_dependency(from_position, from_level, name, to_level, formula_salary, formula_bonus)
        else:
            controller.remove_dependency(name, to_level)

    controller.calculate_salaries()
    return {"message": f"Rules updated for '{name}'."}


@app.get("/api/export-csv")
def export_csv():
    if not controller.positions:
        raise HTTPException(status_code=400, detail="There is no data to save.")
    csv_text = controller.export_csv_text()
    return Response(
        content=csv_text.encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="salaries.csv"'},
    )


@app.post("/api/import-csv")
async def import_csv(file: UploadFile = File(...)):
    raw_bytes = await file.read()
    try:
        csv_text = raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="CSV file must be UTF-8 encoded.")

    try:
        controller.load_from_csv_text(csv_text)
        return {"message": "Data loaded successfully."}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
