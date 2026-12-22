# Salary Dependency Manager (FastAPI Web)

Phiên bản web sử dụng **FastAPI** của ứng dụng Salary Dependency Manager.

## Cài đặt và chạy local

```powershell
cd "d:\00. Private\Copy of Task5 - project\salary_dependency_manager_web"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn web_app:app --reload
```

- Giao diện web: http://127.0.0.1:8000
- Tài liệu API (Swagger UI): http://127.0.0.1:8000/docs
