# CAD/DWG анализ

В демо-бэкенде обработка CAD-файлов выполняется через endpoint `POST /api/analyze-cad`.

## Что поддерживается

- Входные расширения: `.dwg`, `.dxf`, `.slddrw`, `.sldprt`, `.sldasm`, `.drw`.
- Для `.dwg` используется цепочка:
  1. конвертация в DXF через ODA File Converter (или кастомную CLI-команду),
  2. чтение DXF через `ezdxf`,
  3. построение совместимого JSON результата и текстового отчёта.

## Переменные окружения

- `DEMO_DWG2DXF_CMD_TEMPLATE` — опциональный шаблон команды конвертации, например:
  - `dwg2dxf "{input}" "{output}"`
- `DEMO_ODA_CONVERTER_BIN` — имя/путь к ODA CLI (по умолчанию `ODAFileConverter`).
- `DEMO_ODA_OUTPUT_VERSION` — выходная версия DXF для ODA (по умолчанию `ACAD2018`).
- `DEMO_ODA_TIMEOUT_SECONDS` — таймаут конвертации (по умолчанию `30`).

## Формат ответа `/api/analyze-cad`

```json
{
  "ok": true,
  "filename": "drawing.dwg",
  "report_text": "....",
  "textual_description": "....",
  "analysis_data": {
    "metadata": {
      "file_name": "drawing.dwg",
      "units": "Millimeters",
      "version": "AC1027"
    },
    "title_block": {
      "part_name": "БПАГ.313319.15.50.401 Корпус",
      "designation": "БПАГ.313319.15.50.401",
      "material": "ХВГ",
      "gost_material": "ГОСТ 5950-2000"
    },
    "technical_requirements": {
      "hardness": "HRC 55..59",
      "note": "Извлечено из ТТ или сгенерировано автоматически"
    },
    "stock": {
      "type": "Сортовой прокат",
      "diameter_mm": 180,
      "gost": "ГОСТ 2590-2006"
    },
    "dimensions_and_tolerances": [],
    "geometric_tolerances": [],
    "tools_by_operation": {},
    "cutting_data": {},
    "time_standards": [],
    "standards_explanation": [],
    "tables": [],
    "geometry": {
      "lines": [],
      "circles": [],
      "polylines": [],
      "arcs": [],
      "dimensions": []
    },
    "entity_dump": [],
    "layers": [],
    "text_annotations": [],
    "blocks": [],
    "bounding_box": [0, 0, 0, 0],
    "dwg_metadata": {
      "units": "Millimeters",
      "version": "AC1027"
    },
    "anomalies": [],
    "textual_description": "..."
  }
}
```

`report_text` оставлен для совместимости фронтенда и сейчас заполняется тем же значением, что и `textual_description`.

### Принцип заполнения разделов

- Разделы отчета присутствуют всегда.
- Если поле не найдено в DWG: ставится `Не найдено`.
- Если раздел рассчитан эвристикой по базе знаний: ставится пометка `Сгенерировано автоматически`.

