import csv
import json
import io
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from core.config import LABOR_COST_PER_HOUR


def _to_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().replace(" ", "").replace(",", ".")
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _to_int(value: Any) -> Optional[int]:
    number = _to_float(value)
    if number is None or number <= 0:
        return None
    return int(round(number))


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def csv_text_to_settings_block(raw: str) -> str:
    """Преобразует CSV в компактный текст для передачи в промпт ИИ."""
    raw = (raw or "").strip()
    if not raw:
        return ""
    sample = raw[:2048]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        reader = csv.reader(io.StringIO(raw), dialect)
    except csv.Error:
        reader = csv.reader(io.StringIO(raw), delimiter=";")
    rows = [[cell.strip() for cell in row if cell.strip()] for row in reader]
    rows = [row for row in rows if row]
    if not rows:
        return ""

    header = rows[0]
    data_rows = rows[1:] if len(rows) > 1 else rows
    has_header = any(not _to_float(cell) for cell in header)
    if not has_header:
        data_rows = rows
        header = []

    formatted = []
    for row in data_rows:
        if header and len(header) == len(row):
            formatted.append("; ".join(f"{key}: {value}" for key, value in zip(header, row)))
        else:
            formatted.append("; ".join(row))
    return "\n".join(formatted)


def format_material_prices_for_prompt(raw: str, default_price: Optional[float] = None) -> List[str]:
    """Преобразует закупочные цены материалов пользователя (TSV/CSV/текст) в структурированный блок для ИИ."""
    lines: List[str] = []
    text = (raw or "").strip()
    parsed_items: List[str] = []

    if text:
        for line in text.splitlines():
            line_str = line.strip()
            if not line_str:
                continue
            if "\t" in line_str or ";" in line_str:
                parts = [p.strip() for p in (line_str.split("\t") if "\t" in line_str else line_str.split(";"))]
                if len(parts) >= 2:
                    if parts[0].isdigit() and len(parts) >= 3:
                        name = parts[1]
                        unit = parts[2] if len(parts) > 2 and parts[2] else "кг"
                        price_str = parts[4] if len(parts) >= 5 and parts[4] else (parts[3] if len(parts) == 4 and parts[3] else "")
                    else:
                        name = parts[0]
                        unit = "кг"
                        price_str = parts[1]
                    price_val = _to_float(price_str)
                    if name and price_val is not None:
                        parsed_items.append(f"- {name}: {price_val:.2f} руб/{unit}")
                    elif name and price_str:
                        parsed_items.append(f"- {name}: {price_str} руб/{unit}")
                    elif name:
                        parsed_items.append(f"- {name}")
            else:
                parsed_items.append(f"- {line_str.lstrip('- ')}")

    if parsed_items:
        lines.append("ПРАЙС-ЛИСТ ЗАКУПОЧНЫХ ЦЕН МАТЕРИАЛОВ ПРЕДПРИЯТИЯ (СТРОГИЙ ПРИОРИТЕТ ДЛЯ РАСЧЁТА СЕБЕСТОИМОСТИ МАТЕРИАЛА):")
        lines.extend(parsed_items)
    if default_price:
        lines.append(f"Базовая цена материала по умолчанию (если марка материала не найдена в прайс-листе): {default_price:.2f} руб/кг.")
    return lines


@dataclass
class EnterpriseSettings:
    """Индивидуальные исходные данные предприятия для экономики и нормирования."""

    labor_cost_per_hour: Optional[float] = None
    employee_fot_per_month: Optional[float] = None
    working_hours_per_month: Optional[float] = 168.0
    default_material_price_per_kg: Optional[float] = None
    material_prices_text: str = ""
    tool_database_text: str = ""
    tool_cost_per_part: Optional[float] = None
    consumables_cost_per_part: Optional[float] = None
    overhead_percent: Optional[float] = None
    batch_size: Optional[int] = None
    series_size: Optional[int] = None

    @classmethod
    def from_dict(cls, raw: Optional[Dict[str, Any]]) -> "EnterpriseSettings":
        raw = raw or {}
        return cls(
            labor_cost_per_hour=_to_float(raw.get("labor_cost_per_hour")),
            employee_fot_per_month=_to_float(raw.get("employee_fot_per_month")),
            working_hours_per_month=_to_float(raw.get("working_hours_per_month")) or 168.0,
            default_material_price_per_kg=_to_float(raw.get("default_material_price_per_kg")),
            material_prices_text=_clean_text(raw.get("material_prices_text")),
            tool_database_text=_clean_text(raw.get("tool_database_text")),
            tool_cost_per_part=_to_float(raw.get("tool_cost_per_part")),
            consumables_cost_per_part=_to_float(raw.get("consumables_cost_per_part")),
            overhead_percent=_to_float(raw.get("overhead_percent")),
            batch_size=_to_int(raw.get("batch_size")),
            series_size=_to_int(raw.get("series_size")),
        )

    @classmethod
    def from_json(cls, raw: Optional[str]) -> "EnterpriseSettings":
        if not raw:
            return cls()
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return cls()
        if not isinstance(data, dict):
            return cls()
        return cls.from_dict(data)

    def effective_labor_cost_per_hour(self) -> float:
        if self.labor_cost_per_hour and self.labor_cost_per_hour > 0:
            return self.labor_cost_per_hour
        if (
            self.employee_fot_per_month
            and self.employee_fot_per_month > 0
            and self.working_hours_per_month
            and self.working_hours_per_month > 0
        ):
            return self.employee_fot_per_month / self.working_hours_per_month
        return float(LABOR_COST_PER_HOUR)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "labor_cost_per_hour": self.labor_cost_per_hour,
            "employee_fot_per_month": self.employee_fot_per_month,
            "working_hours_per_month": self.working_hours_per_month,
            "default_material_price_per_kg": self.default_material_price_per_kg,
            "material_prices_text": self.material_prices_text,
            "tool_database_text": self.tool_database_text,
            "tool_cost_per_part": self.tool_cost_per_part,
            "consumables_cost_per_part": self.consumables_cost_per_part,
            "overhead_percent": self.overhead_percent,
            "batch_size": self.batch_size,
            "series_size": self.series_size,
            "effective_labor_cost_per_hour": self.effective_labor_cost_per_hour(),
        }

    def to_storage_dict(self) -> Dict[str, Any]:
        """Сериализация для БД: только поля ввода, без вычисляемой ставки."""
        return {
            "labor_cost_per_hour": self.labor_cost_per_hour,
            "employee_fot_per_month": self.employee_fot_per_month,
            "working_hours_per_month": self.working_hours_per_month,
            "default_material_price_per_kg": self.default_material_price_per_kg,
            "material_prices_text": self.material_prices_text,
            "tool_database_text": self.tool_database_text,
            "tool_cost_per_part": self.tool_cost_per_part,
            "consumables_cost_per_part": self.consumables_cost_per_part,
            "overhead_percent": self.overhead_percent,
            "batch_size": self.batch_size,
            "series_size": self.series_size,
        }

    def prompt_block(self) -> str:
        labor_rate = self.effective_labor_cost_per_hour()
        lines = [
            "ИСХОДНЫЕ ДАННЫЕ ПРЕДПРИЯТИЯ ДЛЯ РАСЧЕТОВ:",
            f"Эффективная ставка труда: {labor_rate:.2f} руб/час.",
        ]
        if self.labor_cost_per_hour:
            lines.append(f"Нормо час введен пользователем: {self.labor_cost_per_hour:.2f} руб/час.")
        if self.employee_fot_per_month:
            lines.append(
                f"ФОТ сотрудника: {self.employee_fot_per_month:.2f} руб/мес при "
                f"{self.working_hours_per_month:.2f} ч/мес."
            )
        material_lines = format_material_prices_for_prompt(
            self.material_prices_text, self.default_material_price_per_kg
        )
        if material_lines:
            lines.extend(material_lines)
        if self.tool_database_text:
            lines.append(
                f"Справочник оборудования и ставок предприятия (нормы времени Тшт и Тпз рассчитывай ИНДИВИДУАЛЬНО по геометрии и допускам текущего чертежа, не копируй примеры из справочника): {self.tool_database_text}."
            )
        if self.tool_cost_per_part:
            lines.append(
                f"Базовый ориентир инструментальной составляющей (для сложной мехобработки со временем ~30 мин): {self.tool_cost_per_part:.2f} руб/дет. "
                "ВАЖНО: масштабируй износ инструмента пропорционально реальному машинному времени Тшт и материалу (для быстрых операций Тшт <= 5–10 мин или лазерной резки простая деталь/пластина требует ~5–30 руб/дет., а не полную базовую ставку!)."
            )
        if self.consumables_cost_per_part:
            lines.append(
                f"Базовый ориентир расходников и СОЖ (для сложной мехобработки ~30 мин): {self.consumables_cost_per_part:.2f} руб/дет. "
                "Масштабируй пропорционально реальному времени работы станка Тшт и габаритам детали (для мелких пластин/листа < 5 мин: ~5–20 руб/дет.)."
            )
        if self.overhead_percent is not None:
            lines.append(
                f"Базовый норматив накладных расходов предприятия (если не детализировано в таблице нормативов ОПР/ОХР/АУР выше): {self.overhead_percent:.2f}% от фонда оплаты труда (ФОТ рабочих). "
                "СТРОГО: начислять ТОЛЬКО на затраты на оплату труда (ФОТ), НЕ начислять на стоимость металла/сырья и не суммировать дважды с ОПР!"
            )
        batch_n = self.batch_size if (self.batch_size and self.batch_size > 0) else 1
        series_n = self.series_size if (self.series_size and self.series_size > 0) else 100
        lines.append(
            f"ПАРАМЕТРЫ ПАРТИИ И СЕРИЙНОСТИ ДЛЯ РАСЧЕТОВ:\n"
            f"- Количество деталей в партии (текущий заказ / запуск): {batch_n} шт.\n"
            f"- Количество деталей в серии (базовый плановый тираж): {series_n} шт.\n"
            f"СТРОГО ВЫПОЛНИ ДВУХУРОВНЕВЫЙ ЭКОНОМИЧЕСКИЙ РАСЧЕТ:\n"
            f"1. СЕРИЙНЫЙ РАСЧЕТ (при тираже {series_n} шт.): Tpz делить на размер серии {series_n} (Tpz/{series_n}), инструмент и оснастку делить на {series_n} шт. Рассчитать минимальную себестоимость и цену 1 детали в серии;\n"
            f"2. ПАРТИЙНЫЙ РАСЧЕТ (на текущую партию из {batch_n} шт.): Tpz делить на размер партии {batch_n} (Tpz/{batch_n}). Рассчитать полную стоимость всей партии из {batch_n} шт. и стоимость 1 детали в данной партии.\n"
            f"В конце раздела 'ЭКОНОМИЧЕСКИЙ РАСЧЕТ' ОБЯЗАТЕЛЬНО выведи раздельные итоговые строки:\n"
            f"- 'Стоимость 1 детали в серии (при тираже {series_n} шт.): [сумма] руб. (без НДС), с НДС (22%): [сумма] руб.'\n"
            f"- 'Стоимость партии деталей из {batch_n} шт. (с учетом запуска и наладки): [сумма] руб. (без НДС), с НДС (22%): [сумма] руб.'\n"
            f"- 'Себестоимость одной детали (без НДС): [сумма] руб.'\n"
            f"- 'Цена продажи с учетом прибыли (без НДС): [сумма] руб.'\n"
            f"- 'Итоговая цена с НДС (22%): [сумма] руб.'"
        )
        lines.append(
            "СТРОГОЕ ПРАВИЛО: если пользователь указал цену материала в прайс-листе предприятия или ставку нормо-часа, "
            "ИСПОЛЬЗУЙ ИМЕННО ЭТИ ЗНАЧЕНИЯ! Запрещено подменять указанные цены материалов среднерыночными или устаревшими шаблонами. "
            "Недостающие значения можно оценивать, но каждое такое значение помечай как допущение."
        )
        return "\n".join(lines)
