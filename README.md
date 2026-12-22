# Salary Dependency Manager

Ứng dụng quản lý lương, thưởng theo **4 cấp bậc (Level 1–4)** với công thức phụ thuộc giữa các cấp và giữa các vị trí, hỗ trợ lưu/nạp dữ liệu qua file CSV.

## Cấu trúc dự án

- `salary_dependency_manager/`: Phiên bản desktop sử dụng **Python Tkinter** (mô hình MVC).
- `salary_dependency_manager_web/`: Phiên bản web sử dụng **FastAPI** + giao diện HTML/CSS/JS.

## Chạy phiên bản Web (FastAPI)

```powershell
cd salary_dependency_manager_web
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn web_app:app --reload
```

- Giao diện web: http://127.0.0.1:8000
- Tài liệu API (Swagger UI): http://127.0.0.1:8000/docs

## Chạy phiên bản Desktop (Tkinter)

```powershell
cd salary_dependency_manager
python main.py
```
