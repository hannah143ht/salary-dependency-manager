let currentPositions = [];
let editingPositionName = null;

const tbody = document.getElementById("positions-tbody");
const statusBanner = document.getElementById("status-banner");
const addForm = document.getElementById("form-add-position");
const inputName = document.getElementById("input-position-name");
const btnSaveCsv = document.getElementById("btn-save-csv");
const inputLoadCsv = document.getElementById("input-load-csv");

const modal = document.getElementById("rule-modal");
const modalTitle = document.getElementById("modal-title");
const rulesTbody = document.getElementById("rules-tbody");
const modalError = document.getElementById("modal-error");
const btnCloseModal = document.getElementById("btn-close-modal");
const btnCancelRules = document.getElementById("btn-cancel-rules");
const btnSaveRules = document.getElementById("btn-save-rules");

function showBanner(message, type = "success") {
  statusBanner.textContent = message;
  statusBanner.className = `banner ${type}`;
}

function formatNumber(val) {
  return Number.isInteger(val) ? String(val) : Number(val.toFixed(2)).toString();
}

async function fetchPositions() {
  const res = await fetch("/api/positions");
  const data = await res.json();
  currentPositions = data.positions || [];
  renderTable();
}

function renderTable() {
  tbody.innerHTML = "";
  if (currentPositions.length === 0) {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td colspan="14" style="text-align:center;color:#6b7280;padding:20px;">Chưa có vị trí nào. Hãy thêm vị trí hoặc Load file CSV.</td>`;
    tbody.appendChild(tr);
    return;
  }

  for (const pos of currentPositions) {
    const tr = document.createElement("tr");
    tr.addEventListener("dblclick", () => openRuleModal(pos.name));

    const nameTd = document.createElement("td");
    nameTd.textContent = pos.name;
    tr.appendChild(nameTd);

    for (const lvl of pos.levels) {
      const sTd = document.createElement("td");
      sTd.textContent = formatNumber(lvl.base_salary);
      const bTd = document.createElement("td");
      bTd.textContent = formatNumber(lvl.bonus);
      const tTd = document.createElement("td");
      tTd.className = "total-cell";
      tTd.textContent = formatNumber(lvl.total);
      tr.append(sTd, bTd, tTd);
    }

    const actionsTd = document.createElement("td");
    const actionsDiv = document.createElement("div");
    actionsDiv.className = "actions-cell";

    const btnEdit = document.createElement("button");
    btnEdit.className = "btn btn-secondary btn-sm";
    btnEdit.textContent = "Edit Rules";
    btnEdit.addEventListener("click", () => openRuleModal(pos.name));

    const btnDel = document.createElement("button");
    btnDel.className = "btn btn-danger btn-sm";
    btnDel.textContent = "Delete";
    btnDel.addEventListener("click", () => deletePosition(pos.name));

    actionsDiv.append(btnEdit, btnDel);
    actionsTd.appendChild(actionsDiv);
    tr.appendChild(actionsTd);

    tbody.appendChild(tr);
  }
}

addForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const name = inputName.value.trim();
  if (!name) return;

  const res = await fetch("/api/positions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name }),
  });
  const data = await res.json();
  if (!res.ok) {
    showBanner(data.detail || "Failed to add position.", "error");
    return;
  }
  inputName.value = "";
  showBanner(data.message, "success");
  await fetchPositions();
});

async function deletePosition(name) {
  const res = await fetch(`/api/positions/${encodeURIComponent(name)}`, {
    method: "DELETE",
  });
  const data = await res.json();
  if (!res.ok) {
    showBanner(data.detail || "Failed to delete position.", "error");
    return;
  }
  showBanner(data.message, "success");
  await fetchPositions();
}

function openRuleModal(positionName) {
  const pos = currentPositions.find((p) => p.name === positionName);
  if (!pos) return;

  editingPositionName = positionName;
  modalTitle.textContent = `Edit Rules - ${positionName}`;
  modalError.classList.add("hidden");
  rulesTbody.innerHTML = "";

  const posNames = currentPositions.map((p) => p.name);

  for (let i = 0; i < 4; i++) {
    const lvl = pos.levels[i];
    const defaultFromPos = lvl.from_position !== null ? lvl.from_position : i === 0 ? "-" : positionName;
    const defaultFromLvl = lvl.from_level !== null ? String(lvl.from_level) : i === 0 ? "-" : String(i);
    const formulaSalary = lvl.formula_salary || "S";
    const formulaBonus = lvl.formula_bonus || "B";

    const tr = document.createElement("tr");

    const tdLevel = document.createElement("td");
    tdLevel.textContent = String(i + 1);

    const tdFromPos = document.createElement("td");
    const selPos = document.createElement("select");
    selPos.dataset.field = "from_position";
    for (const optVal of ["-", ...posNames]) {
      const opt = document.createElement("option");
      opt.value = optVal;
      opt.textContent = optVal;
      if (optVal === defaultFromPos) opt.selected = true;
      selPos.appendChild(opt);
    }
    tdFromPos.appendChild(selPos);

    const tdFromLvl = document.createElement("td");
    const selLvl = document.createElement("select");
    selLvl.dataset.field = "from_level";
    for (const optVal of ["-", "1", "2", "3", "4"]) {
      const opt = document.createElement("option");
      opt.value = optVal;
      opt.textContent = optVal;
      if (optVal === defaultFromLvl) opt.selected = true;
      selLvl.appendChild(opt);
    }
    tdFromLvl.appendChild(selLvl);

    const tdFSalary = document.createElement("td");
    const inSalary = document.createElement("input");
    inSalary.type = "text";
    inSalary.dataset.field = "formula_salary";
    inSalary.value = formulaSalary;
    tdFSalary.appendChild(inSalary);

    const tdFBonus = document.createElement("td");
    const inBonus = document.createElement("input");
    inBonus.type = "text";
    inBonus.dataset.field = "formula_bonus";
    inBonus.value = formulaBonus;
    tdFBonus.appendChild(inBonus);

    tr.append(tdLevel, tdFromPos, tdFromLvl, tdFSalary, tdFBonus);
    rulesTbody.appendChild(tr);
  }

  modal.classList.remove("hidden");
}

function closeRuleModal() {
  modal.classList.add("hidden");
  editingPositionName = null;
}

btnCloseModal.addEventListener("click", closeRuleModal);
btnCancelRules.addEventListener("click", closeRuleModal);

btnSaveRules.addEventListener("click", async () => {
  if (!editingPositionName) return;

  const rows = Array.from(rulesTbody.querySelectorAll("tr"));
  const rules = rows.map((tr, idx) => {
    const fromPosVal = tr.querySelector('[data-field="from_position"]').value;
    const fromLvlVal = tr.querySelector('[data-field="from_level"]').value;
    const fSalary = tr.querySelector('[data-field="formula_salary"]').value.trim();
    const fBonus = tr.querySelector('[data-field="formula_bonus"]').value.trim();

    return {
      level: idx + 1,
      from_position: fromPosVal === "-" ? null : fromPosVal,
      from_level: fromLvlVal === "-" ? null : Number(fromLvlVal),
      formula_salary: fSalary,
      formula_bonus: fBonus,
    };
  });

  const res = await fetch(`/api/positions/${encodeURIComponent(editingPositionName)}/rules`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ rules }),
  });
  const data = await res.json();
  if (!res.ok) {
    modalError.textContent = data.detail || "Failed to update rules.";
    modalError.classList.remove("hidden");
    return;
  }

  closeRuleModal();
  showBanner(data.message, "success");
  await fetchPositions();
});

btnSaveCsv.addEventListener("click", async () => {
  const res = await fetch("/api/export-csv");
  if (!res.ok) {
    const err = await res.json();
    showBanner(err.detail || "Failed to export CSV.", "error");
    return;
  }
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "salaries.csv";
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
  showBanner("Exported salaries.csv", "success");
});

inputLoadCsv.addEventListener("change", async (e) => {
  const file = e.target.files[0];
  e.target.value = "";
  if (!file) return;

  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch("/api/import-csv", {
    method: "POST",
    body: formData,
  });
  const data = await res.json();
  if (!res.ok) {
    showBanner(data.detail || "Failed to load CSV.", "error");
    return;
  }
  showBanner(data.message, "success");
  await fetchPositions();
});

fetchPositions();
