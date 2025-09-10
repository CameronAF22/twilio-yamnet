@echo off
REM Twilio-YAMNet Development Batch Script for Windows

if "%1"=="help" goto help
if "%1"=="install" goto install
if "%1"=="dev" goto dev
if "%1"=="server" goto server
if "%1"=="test" goto test
if "%1"=="lint" goto lint
if "%1"=="format" goto format
if "%1"=="clean" goto clean
if "%1"=="setup-hooks" goto setup-hooks
goto help

:help
echo Available commands:
echo   install     - Install dependencies
echo   dev         - Start development server with hot reload
echo   server      - Start production server
echo   test        - Run tests
echo   lint        - Run linting
echo   format      - Format code with black
echo   clean       - Clean up cache files
echo   setup-hooks - Setup pre-commit hooks
goto end

:install
pip install -r requirements.txt
goto end

:dev
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
goto end

:server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
goto end

:test
pytest tests/ -v
goto end

:lint
flake8 app/ tests/
mypy app/
goto end

:format
black app/ tests/
goto end

:clean
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"
del /s /q *.pyc 2>nul
del /s /q *.pyo 2>nul
del /s /q *.pyd 2>nul
for /d /r . %%d in (*.egg-info) do @if exist "%%d" rd /s /q "%%d"
for /d /r . %%d in (.pytest_cache) do @if exist "%%d" rd /s /q "%%d"
for /d /r . %%d in (.mypy_cache) do @if exist "%%d" rd /s /q "%%d"
del /q .coverage 2>nul
goto end

:setup-hooks
pre-commit install
goto end

:end
