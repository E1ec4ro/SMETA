from pathlib import Path
import subprocess
import sys

DEMO_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = DEMO_DIR.parent
FRONTEND_DIR = DEMO_DIR / "frontend"
API_DIR = REPO_ROOT / "smeta-backend" if (REPO_ROOT / "smeta-backend").exists() else (REPO_ROOT / "api_backend_source")
_venv_py = API_DIR / ".venv" / "Scripts" / "python.exe"
API_PYTHON = _venv_py if _venv_py.exists() else Path(sys.executable)

if str(DEMO_DIR) not in sys.path:
    sys.path.insert(0, str(DEMO_DIR))


def test_detect_suggested_tech_process_via_api_venv():
    """Тестирование детекции техпроцесса в окружении api_backend_source."""
    api_dir_str = str(API_DIR).replace("\\", "/")
    script = (
        "import sys\n"
        f"sys.path.insert(0, r'{api_dir_str}')\n"
        "from api.web_server import detect_suggested_tech_process\n\n"
        "# 1. Лазерная резка по ключевым словам резюме\n"
        "r1 = detect_suggested_tech_process(None, 'detail.pdf', 'Листовая пластина 2 мм, требуется лазерная резка')\n"
        "assert r1['code'] == 'laser', f'Expected laser, got {r1}'\n\n"
        "# 2. Мехобработка для вала\n"
        "r2 = detect_suggested_tech_process(None, 'val.pdf', 'Вал ступенчатый, токарная обработка, чистовое точение')\n"
        "assert r2['code'] == 'metal', f'Expected metal, got {r2}'\n\n"
        "# 3. Сборочный чертеж\n"
        "r3 = detect_suggested_tech_process(None, 'rama_sb.pdf', 'Сборочный чертеж рамы, сварка швами Т1, 5 позиций')\n"
        "assert r3['code'] == 'assembly_welding', f'Expected assembly_welding, got {r3}'\n\n"
        "print('DETECT_OK')\n"
    )

    res = subprocess.run(
        [str(API_PYTHON), "-c", script],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "DETECT_OK" in res.stdout


def test_demo_analyze_complete_model():
    """Тестирование модели AnalyzeCompleteBody в demo_version/backend/main.py."""
    from backend.main import AnalyzeCompleteBody

    body = AnalyzeCompleteBody(
        session_id="test_sess_abcdef123",
        answers=["Ответ 1", "Ответ 2"],
        batch_size=100,
        tech_process="laser",
    )
    assert body.session_id == "test_sess_abcdef123"
    assert body.answers == ["Ответ 1", "Ответ 2"]
    assert body.batch_size == 100
    assert body.series_size == 100
    assert body.tech_process == "laser"


def test_frontend_dnd_and_modal_assets():
    """Проверка наличия всех элементов Drag-and-Drop, режима Авто и модального окна уточнений."""
    index_html = (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")
    app_js = (FRONTEND_DIR / "static" / "app.js").read_text(encoding="utf-8")
    style_css = (FRONTEND_DIR / "static" / "style.css").read_text(encoding="utf-8")

    # 1. HTML: Кнопка режима Авто
    assert 'id="techProcessAutoBtn"' in index_html
    assert "0. Автоопределение (рекомендация ИИ по чертежу)" in index_html

    # 2. CSS: Дропзона и стили перетаскивания
    assert ".analyze-setup-drawing-dropzone.is-dragover" in style_css
    assert "pointer-events: auto" in style_css

    # 3. CSS: Зеленый блок рекомендации техпроцесса и инпут размера партии
    assert ".clarify-tech-box" in style_css
    assert ".clarify-batch-box" in style_css
    assert ".clarify-batch-input" in style_css

    # 4. JS: Режим Авто по умолчанию
    assert 'let currentTechProcess = "auto";' in app_js
    assert "setupDrawingDropzone" in app_js
    assert "clarifyTechConfirmBtn" in app_js
    assert "clarifyTechChangeBtn" in app_js
    assert "clarifyBatchSizeInput" in app_js
    assert "clarifySeriesSizeInput" in app_js
    assert "showAnalysisLoadingScreen" in app_js
    assert "analysisLoadingOverlay" in index_html
    assert ".analysis-loading-overlay" in style_css
    assert ".analysis-gear--main" in style_css
    assert "data.needs_clarification && data.session_id" in app_js


def test_ui_waiting_clarification_and_file_safety():
    """Проверка предотвращения срыва анализа в idle и защиты поля выбора файла."""
    app_js = (FRONTEND_DIR / "static" / "app.js").read_text(encoding="utf-8")

    # 1. fileInput.click не должен стирать fileInput.value на клике
    assert 'fileInput.addEventListener("click"' not in app_js

    # 2. setBusy блокирует кнопку и показывает статус ожидания уточнений
    assert 'outcomeWhenIdle === "waiting_clarification"' in app_js
    assert "btnAnalyze.disabled = true" in app_js
    assert "Ожидание подтверждения" in app_js

    # 3. Успешный анализ выставляет зеленый статус
    assert 'statusEl.textContent = "✅ Анализ завершен";' in app_js

    # 4. Заголовки модального окна адаптируются
    assert "Подтверждение параметров изготовления" in app_js
