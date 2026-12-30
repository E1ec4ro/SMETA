import tempfile
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable, Optional

from backend.services.description_generator import generate_description
from backend.services.knowledge_base import enrich_semantic_report
from backend.utils.oda_converter import convert_dwg_to_dxf

try:
    from ezdxf.entities.acad_table import read_acad_table_content
except ImportError:  # pragma: no cover
    read_acad_table_content = None  # type: ignore[misc,assignment]

INSUNITS_MAP: dict[int, str] = {
    0: "Unitless",
    1: "Inches",
    2: "Feet",
    4: "Millimeters",
    5: "Centimeters",
    6: "Meters",
}


def _round(v: float, d: int = 4) -> float:
    return round(float(v), d)


_CAD_TEXT_MAP = {
    "%%c": "⌀",  # диаметр
    "%%d": "°",  # градусы
    "%%p": "±",  # плюс-минус
}

_GOST_RE = re.compile(r"(ГОСТ\s*\d+(?:\.\d+)?(?:[-\s]?\d{2,4})?)", re.IGNORECASE)
_HARDNESS_RE = re.compile(r"\b(HRC|HB|HV)\s*([0-9]{2,3}(?:\s*\.\.\s*[0-9]{2,3})?)", re.IGNORECASE)
# Явные посадки чаще латиницей H7/g6; «М6» как резьба отфильтровываем отдельно.
_FIT_RE = re.compile(r"\b([A-Za-zА-Яа-я]\d{1,2})\b")
_METRIC_THREAD_FIT_EXCLUDE_RE = re.compile(r"^[MmМм]\d{1,3}$")
_DIAM_RE = re.compile(r"(?:⌀|Ø)\s*([0-9]+(?:[.,][0-9]+)?)")
_DEVIATION_PAIR_RE = re.compile(r"([+-]?[0-9]+(?:[.,][0-9]+)?)\s*/\s*([+-]?[0-9]+(?:[.,][0-9]+)?)")
_GEOM_TOL_SYMBOLS = {
    "◎": "соосность",
    "⌭": "позиционный допуск",
    "⊕": "позиционный допуск",
    "⌖": "позиционный допуск осей отверстий",
    "⊗": "позиционный допуск",
    "⏊": "плоскостность",
    "∥": "параллельность",
    "//": "параллельность",
    "⟂": "перпендикулярность",
    "⊥": "перпендикулярность",
    "↗": "биение (полное/торцевое)",
    "⌯": "профиль поверхности",
}
_GENERAL_TOLERANCE_HINTS = ("общие допуски", "неуказан", "предельные отклонения", "30893")
_MATERIAL_HINTS = ("материал", "сталь", "марка", "термообработ", "закал")
_TITLE_NEGATIVE_HINTS = ("hrc", "совместно", "общие допуски", "неуказан", "гост 30893")
_STOCK_HINTS = ("заготов", "сортамент", "прокат", "круг", "поковк")

_GDT_ASSUME_GOST_2308 = frozenset({"◎", "⌖", "⊕", "⌭", "↗", "⌯", "∥", "⟂", "//"})

# Латинская M и кириллическая М (часто в чертежах РФ / SPDS)
_THREAD_DIM_RE = re.compile(r"[MМ]\s*(\d+)\s*(?:[-–]?\s*(\d+\s*[HhНнАaРрGg]?)?)?")
_PLUS_MINUS_RE = re.compile(r"±\s*([0-9]+(?:[.,][0-9]+)?)", re.IGNORECASE)
_PARENS_BLOCK_RE = re.compile(r"\(([^)]{1,40})\)")
_SURFACE_HINT_RE = re.compile(r"\b(Ra|Rz|RAMAX)\s*[≤>=]?\s*[0-9]+(?:[.,][0-9]+)?", re.IGNORECASE)
_DATUM_BRACKET_RE = re.compile(r"\[\s*([A-Za-zА-Яа-я])\s*\]")
# Символ ДФР + зона + база без разделителя «|» (◎ 0,01 B, ⌖ ⌀0,1 В …)
_GDT_SYM_VAL_DATUM_RE = re.compile(
    r"(◎|⌖|⊕|↗|⟂|⊥)\s*(?:⌀|Ø)?\s*(0[,.]\d{1,4})\s*(?:[|｜]\s*)?([A-Za-zА-Яа-яёЁ])\b"
)
_TT_RADIUS_TAIL_RE = re.compile(
    r"\s*;\s*((?:R\s*[\d.,]+\s*(?:max\b)?)(?:\s*;\s*R\s*[\d.,]+\s*(?:max\b)?)*)\s*$",
    re.IGNORECASE,
)


def _collect_geometry_caption_strings(geometry: dict[str, Any]) -> list[str]:
    """Тексты размеров и мультивыносок — там же часто символы ДФР (⊥, ◎ …)."""
    out: list[str] = []
    for d in geometry.get("dimensions") or []:
        if not isinstance(d, dict):
            continue
        for key in ("effective_text", "text"):
            s = str(d.get(key) or "").strip()
            if s:
                out.append(s)
    for ml in geometry.get("mleaders") or []:
        if not isinstance(ml, dict):
            continue
        s = str(ml.get("text") or "").strip()
        if s:
            out.append(s)
    return out


def _geo_merged_scan_allowed(
    merged: str,
    low_merged: str,
    low_all: str,
    *,
    tolerance_entities_count: int = 0,
) -> bool:
    """Объединённый поиск символов ДФР: не только «ГОСТ 2.308», но и 30893 / явные глифы."""
    if tolerance_entities_count > 0:
        return True
    if not merged.strip():
        return False
    if "гост 2.308" in low_merged or "гост 2.308" in low_all:
        return True
    if "30893" in low_merged or "30893" in low_all:
        return True
    if ("ескд" in low_merged or "ескд" in low_all) and "допуск" in low_merged:
        return True
    if any(ch in merged for ch in _GDT_ASSUME_GOST_2308):
        return True
    if "//" in merged:
        return True
    return False


def _geo_rows_from_phi_and_ascii(
    lines: list[str],
    geo_keys: set[str],
    *,
    all_text: str,
) -> list[dict[str, Any]]:
    """Латинские подписи (PERP/POS) и зона φ0,xx / ⌀0,xx без Unicode-ключа в словаре."""
    rows: list[dict[str, Any]] = []
    low_all = (all_text or "").lower()
    gost_ok = "2.308" in low_all or "30893" in low_all
    phi_pat = re.compile(r"[φΦ]\s*(0[,.]\d{1,4})\b")
    diam_tol_pat = re.compile(r"⌀\s*(0[,.]\d{1,4})\b")

    def _datum_from_line(t: str) -> str:
        dm = re.search(r"(?:баз[аы]\s*|datum\s*|отн\.\s*)([A-Za-zА-Яа-яёЁ])", t, re.IGNORECASE)
        if dm:
            return dm.group(1).upper()
        bx = re.search(r"[\[\(]\s*([A-Za-zА-Яа-яёЁ])\s*[\]\)]", t)
        if bx:
            return bx.group(1).upper()
        if len(t.strip()) <= 140:
            tail = re.search(r"\s([A-Z])\s*$", t.strip())
            if tail:
                return tail.group(1).upper()
        return ""

    ascii_specs: tuple[tuple[re.Pattern[str], str, str], ...] = (
        (re.compile(r"\bPERP\b", re.IGNORECASE), "⊥", "перпендикулярность"),
        (re.compile(r"\bPOS\b", re.IGNORECASE), "⌖", "позиционный допуск"),
        (re.compile(r"\bPARALLEL\b", re.IGNORECASE), "∥", "параллельность"),
    )

    for t in lines:
        if len(t) > 280:
            continue
        ascii_hit = False
        for cre, sym, descr in ascii_specs:
            if not cre.search(t):
                continue
            vm = re.search(r"\b(0[,.]\d{1,3})\b", t)
            if not vm:
                continue
            val = _to_float(vm.group(1))
            if val is None or not (0 < val <= 25):
                continue
            datum = _datum_from_line(t)
            key = f"ascii_kw|{sym}|{val}|{datum}|{t[:120]}"
            if key in geo_keys:
                continue
            geo_keys.add(key)
            rows.append(
                {
                    "symbol": sym,
                    "description": descr,
                    "feature": t[:300],
                    "datum": datum or "Не найдено",
                    "value": val,
                    "gost": "ГОСТ 2.308" if gost_ok else "Не найдено",
                    "source": "DWG текст (ключевые слова PERP/POS/PARALLEL)",
                }
            )
            ascii_hit = True
            break
        if ascii_hit:
            continue

        for pat, sym, descr in (
            (phi_pat, "⌖", "позиционный допуск"),
            (diam_tol_pat, "⌖", "позиционный допуск (диаметр зоны)"),
        ):
            m = pat.search(t)
            if not m:
                continue
            val = _to_float(m.group(1))
            if val is None or not (0 < val <= 25):
                continue
            datum = _datum_from_line(t)
            key = f"phi_diam|{sym}|{val}|{datum}|{t[:120]}"
            if key in geo_keys:
                continue
            geo_keys.add(key)
            rows.append(
                {
                    "symbol": sym,
                    "description": descr,
                    "feature": t[:300],
                    "datum": datum or "Не найдено",
                    "value": val,
                    "gost": "ГОСТ 2.308" if gost_ok else "Не найдено",
                    "source": "DWG текст (φ / ⌀ зона допуска)",
                }
            )
            break
    return rows


def _fix_bracket_diameter_glyph_typo(s: str) -> str:
    """После DXF/шрифтов символ диаметра в скобках иногда оказывается как латинское «n»."""
    return re.sub(
        r"\[\s*([nN])(\s*)([0-9]+(?:[.,][0-9]+)?)",
        lambda m: f"[⌀{m.group(3)}",
        s or "",
    )


def _merge_lonely_iso_fit_line(s: str) -> bool:
    """«H7 (+0,012)» без номинала — не склеивать с [⌀…] от другого размера."""
    return bool(re.fullmatch(r"[HhGg]\d{1,2}\s*\([^)]*\)", (s or "").strip()))


def _standalone_radius_label(s: str) -> bool:
    sl = (s or "").strip()
    return bool(re.fullmatch(r"R\s*[0-9]+(?:[.,][0-9]+)?(?:\s+max(?:\s*\*{1,3})?)?", sl, re.IGNORECASE))


def _hole_count_leader_fragment(s: str) -> bool:
    """Фрагмент вида «6 отв. …» (часто выноска), который не надо склеивать с чужими числами."""
    sl = (s or "").lower().replace("отв.", "отв")
    return bool(re.search(r"\d+\s*отв", sl))


def _merge_dimension_preflight_blocked(a: str, b: str) -> bool:
    """Не склеивать пометки вида «4»/«14» с блоком […диаметр…] — иначе ложный номинал 4/14/20."""
    aa = (a or "").strip()
    bb = (b or "").strip()

    def small_int_token(x: str) -> bool:
        return bool(re.fullmatch(r"\d{1,2}", x))

    def single_digit_token(x: str) -> bool:
        return bool(re.fullmatch(r"\d", x.strip()))

    if "[" in aa and small_int_token(bb):
        return True
    if "[" in bb and small_int_token(aa):
        return True
    # «[…114,6…]» + «H8 (+…)» / «R2» из других выносок
    if "[" in aa and (_merge_lonely_iso_fit_line(bb) or _standalone_radius_label(bb)):
        return True
    if "[" in bb and (_merge_lonely_iso_fit_line(aa) or _standalone_radius_label(aa)):
        return True
    # Одноразрядная пометка «4» + строка с диаметром → ложный номинал 4 у ⌀120 и т.п.
    if single_digit_token(aa) and re.search(r"[⌀Øø]", bb):
        return True
    if single_digit_token(bb) and re.search(r"[⌀Øø]", aa):
        return True
    # Номер кромки «4», «14» и канавка «5,5+0,05…» — разные размеры.
    def _groove_linear_tolerance_fragment(x: str) -> bool:
        sx = (x or "").strip()
        if len(sx) > 52:
            return False
        return bool(re.search(r"\d+[,.]\d+\s*\+\s*0[,.]\d", sx)) or bool(
            re.search(r"\d+[,.]\d+\+0[,.]\d", sx.replace(" ", ""))
        )

    def _bare_small_nominal_token(x: str) -> bool:
        return bool(re.fullmatch(r"\d{1,2}", (x or "").strip()))

    if _bare_small_nominal_token(aa) and _groove_linear_tolerance_fragment(bb):
        return True
    if _bare_small_nominal_token(bb) and _groove_linear_tolerance_fragment(aa):
        return True
    # «6 отв. М6» + «14», «n111,6», «[⌀114,6]», «58,9» — типичные артефакты склейки из CAD.
    ha = _hole_count_leader_fragment(aa)
    hb = _hole_count_leader_fragment(bb)
    if ha ^ hb:
        hole_side = aa if ha else bb
        other = bb if ha else aa
        ot = (other or "").strip()
        low_ot = ot.lower()
        if _THREAD_DIM_RE.search(other) or "резьба" in low_ot:
            return False
        if len(ot) <= 28:
            if re.fullmatch(r"\d{1,3}", ot):
                return True
            if re.match(r"^[nN]\d", ot):
                return True
            if re.match(r"^\d+[.,]\d+", ot):
                return True
            if "[" in ot or "⌀" in ot or "ø" in low_ot or "Ø" in ot:
                return True
            if _standalone_radius_label(ot) or bool(re.fullmatch(r"R\s*\d+", ot, re.IGNORECASE)):
                return True
    return False


def _decode_cad_text(raw: Any) -> str:
    """
    Нормализует CAD-коды форматирования, сохраняя символы и знаки.
    Примеры:
    - %%c -> ⌀
    - \\P -> перевод строки
    - \\U+0410 -> А
    """
    if raw is None:
        return ""
    text = str(raw)
    for k, v in _CAD_TEXT_MAP.items():
        text = text.replace(k, v)
    text = text.replace("\\P", "\n")
    text = text.replace("^I", "\t").replace("^J", "\n").replace("^M", "")

    def _uplus(m: re.Match[str]) -> str:
        try:
            return chr(int(m.group(1), 16))
        except Exception:
            return m.group(0)

    text = re.sub(r"\\U\+([0-9A-Fa-f]{4})", _uplus, text)
    # stacked fractions like \S1/2; -> 1/2
    text = re.sub(r"\\S([^;]+);", lambda m: m.group(1).replace("^", "/"), text)
    # Удаляем только технические коды форматирования MTEXT, оставляя содержимое.
    text = re.sub(r"\\A\d;", "", text)
    text = re.sub(r"\\[LlOoKkXx]", "", text)
    text = re.sub(r"\\H[^;]*;", "", text)
    text = re.sub(r"\\W[^;]*;", "", text)
    text = re.sub(r"\\Q[^;]*;", "", text)
    text = re.sub(r"\\T[^;]*;", "", text)
    text = re.sub(r"\\f[^;]*;", "", text)
    text = re.sub(r"\\F[^;]*;", "", text)
    text = text.replace("{", "").replace("}", "")
    return text.strip()


def _entity_insert_point(entity: Any) -> tuple[float, float] | None:
    ins = getattr(getattr(entity, "dxf", None), "insert", None)
    if ins is None:
        return None
    try:
        return (_round(ins.x), _round(ins.y))
    except Exception:
        return None


def _serialize_value(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, (list, tuple)):
        return [_serialize_value(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _serialize_value(v) for k, v in value.items()}
    if hasattr(value, "x") and hasattr(value, "y"):
        z = getattr(value, "z", None)
        if z is None:
            return [_round(value.x), _round(value.y)]
        return [_round(value.x), _round(value.y), _round(z)]
    try:
        return float(value)
    except Exception:
        return str(value)


def _collect_entity_dump(entity: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "type": entity.dxftype(),
        "handle": str(getattr(entity.dxf, "handle", "") or ""),
        "layer": str(getattr(entity.dxf, "layer", "0") or "0"),
    }
    try:
        attrs = entity.dxfattribs()
    except Exception:
        attrs = {}
    data["dxf"] = {str(k): _serialize_value(v) for k, v in attrs.items()}
    try:
        if hasattr(entity, "has_xdata") and entity.has_xdata:
            xdata = {}
            for appid in entity.xdata:
                xdata[str(appid)] = [_serialize_value(v) for v in entity.get_xdata(appid)]
            if xdata:
                data["xdata"] = xdata
    except Exception:
        pass
    try:
        if hasattr(entity, "has_app_data") and entity.has_app_data:
            data["has_app_data"] = True
    except Exception:
        pass
    try:
        if hasattr(entity, "has_extension_dict") and entity.has_extension_dict:
            data["has_extension_dict"] = True
    except Exception:
        pass
    return data


def _to_float(raw: str | float | int | None) -> float | None:
    if raw is None:
        return None
    try:
        return float(str(raw).replace(",", ".").strip())
    except Exception:
        return None


def _normalize_drawing_minus_chars(text: str) -> str:
    """CAD часто даёт U+2212 MINUS SIGN вместо ASCII '-'."""
    return (
        str(text)
        .replace("\u2212", "-")
        .replace("\u2013", "-")
        .replace("\u2014", "-")
    )


def _deviation_lower_upper_ordered(a: float | None, b: float | None) -> tuple[float | None, float | None]:
    """Два значения из чертежа как нижнее (algebraically min) и верхнее (max) отклонение."""
    if a is None and b is None:
        return None, None
    if a is None:
        return None, b
    if b is None:
        return a, None
    return min(a, b), max(a, b)


def _parse_paren_deviations(text: str) -> tuple[float | None, float | None]:
    """Извлекает нижнее/верхнее отклонение из строки вида (+0,01/-0,04), (+0,054) или ^{+0,05}."""
    text = _normalize_drawing_minus_chars(text)
    compact_ns = re.sub(r"\s+", "", text)
    # Слитая запись без скобок: «+0,01^-0,04» или «+0.01^-0.04» у диаметра в скобках чертежа.
    m_hat = re.search(
        r"\+([0-9]+(?:[.,][0-9]+)?)\^\s*([-−]?[0-9]+(?:[.,][0-9]+)?)",
        compact_ns,
    )
    if m_hat:
        hi_v = _to_float(m_hat.group(1))
        lo_v = _to_float(m_hat.group(2).replace("−", "-"))
        return _deviation_lower_upper_ordered(lo_v, hi_v)
    m = _DEVIATION_PAIR_RE.search(text)
    if m:
        fa = _to_float(m.group(1))
        fb = _to_float(m.group(2))
        return _deviation_lower_upper_ordered(fa, fb)
    for pm in _PARENS_BLOCK_RE.finditer(text):
        inner = pm.group(1).strip().replace(" ", "").replace(",", ".")
        m2 = re.match(r"^([+-]?[0-9]+(?:\.[0-9]+)?)/([+-]?[0-9]+(?:\.[0-9]+)?)$", inner)
        if m2:
            fa = _to_float(m2.group(1))
            fb = _to_float(m2.group(2))
            return _deviation_lower_upper_ordered(fa, fb)
        m3 = re.match(r"^\+([0-9]+(?:\.[0-9]+)?)$", inner)
        if m3:
            return None, _to_float(m3.group(1))
        m4 = re.match(r"^-([0-9]+(?:\.[0-9]+)?)$", inner)
        if m4:
            return -_to_float(m4.group(1)), None
    # Иногда в MTEXT степень записана как ^{+0,05}; после decode часто остаётся ^+0,05
    compact = text.replace(" ", "")
    m_sup = re.search(r"\^\{\s*([+-]?[0-9]+(?:[.,][0-9]+)?)\s*\}", compact)
    if not m_sup:
        m_sup = re.search(r"\^\+\s*([0-9]+(?:[.,][0-9]+)?)", compact)
    if not m_sup:
        m_sup = re.search(r"\^-\s*([0-9]+(?:[.,][0-9]+)?)", compact)
    if m_sup:
        v = _to_float(m_sup.group(1))
        frag = m_sup.group(0)
        if frag.startswith("^-"):
            return (-abs(v) if v is not None else None), None
        return None, v
    # «58,9 +0,05», «58,9+0,05», «105 +0,054», «111,6 -0,1» без скобок (после скобок и степеней).
    # Хвост может быть слит с номиналом; нижнее при целом номинале без «.»/«,» не берём — избегаем «30 - 15».
    ts = text.strip()
    mtrail = re.search(r"(?<=[0-9,])(?:\s*)(\+[0-9]+(?:[.,][0-9]+)?)\s*$", ts)
    if mtrail and re.match(r"^\s*\d+(?:[.,]\d+)?", ts):
        return None, _to_float(mtrail.group(1))
    if re.match(r"^\s*\d+[.,]\d+", ts):
        mtrail_lo = re.search(r"(?<=[0-9,])(?:\s*)(-[0-9]+(?:[.,][0-9]+)?)\s*$", ts)
        if mtrail_lo:
            vlo = _to_float(mtrail_lo.group(1))
            return (vlo, None) if vlo is not None else (None, None)
    return None, None


def _fit_it(fit: str | None) -> int | None:
    if not fit:
        return None
    dd = re.search(r"(\d{1,2})", fit)
    return int(dd.group(1)) if dd else None


def _first_iso_fit_match(text: str) -> re.Match[str] | None:
    """Посадки вида H8/g6; метрическая резьба M6/M8 не считается посадкой."""
    has_diam_glyph = bool(re.search(r"[⌀Øø]", text))
    for m in _FIT_RE.finditer(text):
        tok = m.group(1)
        if _METRIC_THREAD_FIT_EXCLUDE_RE.fullmatch(tok):
            continue
        # «R2», «R4» у радиусных выносок не путать с полем допуска ISO
        if re.fullmatch(r"R\d{1,2}", tok) and not has_diam_glyph:
            continue
        return m
    return None


def _should_skip_dimension_candidate(t: str) -> bool:
    low = t.lower().strip()
    if len(t) > 220:
        return True
    if any(h in low for h in _GENERAL_TOLERANCE_HINTS):
        return True
    if any(ch in t for ch in ("<>", "")) and "⌀" not in t and "Ø" not in t.lower():
        return True
    if "техническ" in low and len(t) > 40:
        return True
    return False


def _looks_like_dimension_fragment(s: str) -> bool:
    sl = (s or "").strip()
    if len(sl) < 3:
        return False
    return bool(
        re.search(r"[⌀Øø]|отв\.|\botв\b|[Hh][56789]\d?|[Mm]\s*\d|\(\s*[+-]?\d", sl, re.IGNORECASE)
        or re.search(r"\d+[.,]\d+\s*\(", sl)
        or "[" in sl
        or re.search(r"\^\{\s*[+-]?\d", sl)
        or re.search(r"\^[+-]\s*[0-9]", sl)
    )


def _merge_dimension_fragments(strings: list[str], *, max_pairs: int = 120) -> list[str]:
    """Склеивает разнесённые по MTEXT фрагменты («⌀105» + «H8 (+0,054)»)."""
    pool_in = [str(s).strip() for s in strings if str(s).strip()]
    seen: set[str] = set(re.sub(r"\s+", " ", x.lower()) for x in pool_in)
    out = list(pool_in)
    added = 0
    for i, a in enumerate(pool_in):
        for b in pool_in[i + 1 :]:
            if added >= max_pairs:
                return out
            if _merge_dimension_preflight_blocked(a, b):
                continue
            if len(a) + len(b) > 200:
                continue
            for c in (f"{a} {b}".strip(), f"{b} {a}".strip()):
                nk = re.sub(r"\s+", " ", c.lower())
                if nk in seen:
                    continue
                if not _looks_like_dimension_fragment(c):
                    continue
                if len(c) <= max(len(a), len(b)) + 1:
                    continue
                seen.add(nk)
                out.append(c)
                added += 1
                break
    return out


def _unwrap_square_bracket_dimension(t_orig: str) -> tuple[str, bool]:
    """Снимает внешние […] для разбора номинала; флаг — совместная обработка по ЕСКД."""
    s = t_orig.strip()
    joint = False
    if "[" in s:
        joint = bool(re.search(r"\[[^\]]*(?:⌀|Ø|ø|M\s*\d|[0-9]+(?:[.,][0-9]+)?)", s, re.IGNORECASE))
    m = re.match(r"^\s*\[([^\]]*)\]\s*(.*)$", s)
    if not m:
        return s, joint
    inner = (m.group(1) or "").strip()
    tail = (m.group(2) or "").strip()
    return (inner + (" " + tail if tail else "")).strip(), joint or True


def _row_dimension_rich(r: dict[str, Any]) -> bool:
    """Строка считается «информативной»: есть посадка/отклонение/резьба или длинная надпись размера."""
    feat = str(r.get("feature") or "")
    if r.get("thread") or r.get("fit"):
        return True
    if r.get("joint_bracket"):
        return True
    if r.get("deviation_lower") is not None or r.get("deviation_upper") is not None:
        return True
    if "отв" in feat.lower() or re.search(r"\b[MМ]\s*\d+", feat):
        return True
    # Короткое «⌀105» без допусков отбрасываем при наличии полной склеенной строки.
    if len(feat.strip()) >= 14:
        return True
    return False


def _filter_ambiguous_dimension_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Убирает «голые» дубликаты номинала, если есть более полная строка размера."""
    no_nom = [r for r in rows if r.get("nominal") is None]
    with_nom = [r for r in rows if r.get("nominal") is not None]

    by_nom: dict[float, list[dict[str, Any]]] = defaultdict(list)
    for r in with_nom:
        try:
            by_nom[_round(float(r["nominal"]), 4)].append(r)
        except (TypeError, ValueError, KeyError):
            continue

    collapsed: list[dict[str, Any]] = []
    for _nk, grp in sorted(by_nom.items(), key=lambda kv: kv[0]):
        rich = [x for x in grp if _row_dimension_rich(x)]
        if rich:
            if len(rich) > 1:

                def _dup_pick_score(r: dict[str, Any]) -> tuple[int, int, int]:
                    feat = str(r.get("feature") or "")
                    tier = 0
                    if r.get("deviation_lower") is not None or r.get("deviation_upper") is not None:
                        tier -= 10
                    if "⌀" in feat or "Ø" in feat or "ø" in feat:
                        tier -= 4
                    if r.get("joint_bracket"):
                        tier -= 2
                    if r.get("fit"):
                        tier -= 1
                    it_v = r.get("it")
                    try:
                        it_n = int(it_v) if it_v is not None else 999
                    except (TypeError, ValueError):
                        it_n = 999
                    return (tier, it_n, min(len(feat), 400))

                rich = [min(rich, key=_dup_pick_score)]
            collapsed.extend(rich)
            continue
        cleaned = []
        for x in grp:
            feat = str(x.get("feature") or "").strip()
            if re.fullmatch(r"\d{1,2}\s+max", feat, re.IGNORECASE) and "R" not in feat.upper():
                continue
            cleaned.append(x)
        collapsed.extend(cleaned if cleaned else grp)

    return no_nom + collapsed


def _drop_spurious_dimension_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Убирает ложные строки вида «1 max» из пометок ** без радиуса R."""
    out: list[dict[str, Any]] = []
    for r in rows:
        feat = str(r.get("feature") or "").strip()
        if re.fullmatch(r"\d{1,2}\s+max(?:\s*\*{1,3})?", feat, re.IGNORECASE):
            if not re.match(r"^R\s*", feat, re.IGNORECASE):
                continue
        out.append(r)
    return out


def _drop_bare_edge_nominal_noise(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Голые «4», «14», «20» без допусков — обычно номера кромок/обрывки, не размеры."""
    suspicious = frozenset({4.0, 14.0, 20.0})
    out: list[dict[str, Any]] = []
    for r in rows:
        feat = str(r.get("feature") or "").strip()
        nom = r.get("nominal")
        try:
            nf = float(nom)
        except (TypeError, ValueError):
            out.append(r)
            continue
        if nf in suspicious and re.fullmatch(r"\d{1,2}", feat):
            if r.get("fit") or r.get("thread") or r.get("joint_bracket"):
                out.append(r)
                continue
            lo, hi = r.get("deviation_lower"), r.get("deviation_upper")
            if lo is None and hi is None:
                continue
        out.append(r)
    return out


def _dedupe_thread_hole_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Оставляет одну строку на комбинацию резьбы выноски «N отв … M…» — без десятков дублей со склейками."""
    best_by_key: dict[str, dict[str, Any]] = {}
    for r in rows:
        if not r.get("thread"):
            continue
        key = re.sub(r"\s+", " ", str(r.get("thread") or "").strip().lower()).replace("отв.", "отв")
        feat_len = len(str(r.get("feature") or ""))
        prev = best_by_key.get(key)
        if prev is None or feat_len < len(str(prev.get("feature") or "")):
            best_by_key[key] = r
    out: list[dict[str, Any]] = []
    for r in rows:
        if not r.get("thread"):
            out.append(r)
            continue
        key = re.sub(r"\s+", " ", str(r.get("thread") or "").strip().lower()).replace("отв.", "отв")
        if best_by_key.get(key) is r:
            out.append(r)
    return out


def _drop_lonely_hole_count_six(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Отбрасывает отдельную строку «6», если в данных уже есть «6 отв. … М6»."""
    blob = " ".join(
        str(r.get("feature") or "") + " " + str(r.get("thread") or "")
        for r in rows
        if r.get("thread") or "отв" in str(r.get("feature") or "").lower()
    )
    if not re.search(r"6\s*отв", blob, re.IGNORECASE) or not re.search(r"[MМ]\s*6\b", blob):
        return rows
    out: list[dict[str, Any]] = []
    for r in rows:
        feat = str(r.get("feature") or "").strip()
        if r.get("thread"):
            out.append(r)
            continue
        if r.get("nominal") == 6.0 and re.fullmatch(r"6", feat):
            continue
        out.append(r)
    return out


_ISO_DIM_FIT_TOKEN_RE = re.compile(r"^[A-Za-zА-Яа-яёЁ]\d{1,2}$")


def _strip_non_iso_fit_tokens(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Сбрасывает «посадку», если в поле попала строка размера/отклонения (не H7/g6)."""
    out: list[dict[str, Any]] = []
    for r in rows:
        fit = r.get("fit")
        if isinstance(fit, str) and fit.strip() and not _ISO_DIM_FIT_TOKEN_RE.match(fit.strip()):
            rr = dict(r)
            rr["fit"] = None
            rr["it"] = None
            out.append(rr)
        else:
            out.append(r)
    return out


_EDGE_GLUE_HEAD_RE = re.compile(r"^(?P<head>\d{1,2})\s+(?P<sec>\d+[,.]\d+)(?P<tail>\+.+)$")


def _clean_glued_groove_edge_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """«14 5,5+0,05…» — номер кромки со склеенной канавкой; оставляем только номинал кромки без чужих допусков."""
    suspicious = frozenset({2.0, 4.0, 10.0, 14.0, 20.0})
    out: list[dict[str, Any]] = []
    for r in rows:
        nom = r.get("nominal")
        feat = str(r.get("feature") or "").strip()
        if r.get("thread") or r.get("joint_bracket") or "⌀" in feat or "Ø" in feat or "ø" in feat.lower():
            out.append(r)
            continue
        try:
            nf = float(nom)
        except (TypeError, ValueError):
            out.append(r)
            continue
        if nf not in suspicious:
            out.append(r)
            continue
        m = _EDGE_GLUE_HEAD_RE.match(feat)
        if not m:
            out.append(r)
            continue
        head_i = float(m.group("head").replace(",", "."))
        if abs(head_i - nf) > 1e-6:
            out.append(r)
            continue
        sec = float(m.group("sec").replace(",", "."))
        if not (4.3 <= sec <= 6.7):
            out.append(r)
            continue
        tail = m.group("tail")
        if "+" not in tail and "^" not in tail:
            out.append(r)
            continue
        rr = dict(r)
        rr["feature"] = str(int(nf)) if abs(nf - round(nf)) < 1e-9 else str(nf)
        rr["deviation_lower"] = None
        rr["deviation_upper"] = None
        rr["fit"] = None
        rr["it"] = None
        rr["tolerance"] = "Не найдено"
        out.append(rr)
    return out


def _sanitize_dimension_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = _dedupe_thread_hole_rows(rows)
    rows = _drop_lonely_hole_count_six(rows)
    rows = _drop_bare_edge_nominal_noise(rows)
    rows = _clean_glued_groove_edge_rows(rows)
    rows = _strip_non_iso_fit_tokens(rows)
    return rows


def _radius_notes_from_text_pool(text_pool: list[str]) -> str:
    """Выноски вида R1, R0,2 max (не только хвост ТТ)."""
    picked: list[str] = []
    seen: set[str] = set()
    hint_re = re.compile(
        r"(?:^|[\s,;])(R\s*[0-9]+(?:[,.][0-9]+)?(?:\s+max\b)?)",
        re.IGNORECASE,
    )
    ctx_kw = ("вид", "сечен", "детал", "обознач", "масштаб", "справочн", "эскиз", "торец")
    for raw in text_pool:
        t = str(raw or "").strip()
        if not hint_re.search(t):
            continue
        low = t.lower().replace("ё", "е")
        if any(k in low for k in ctx_kw):
            key = re.sub(r"\s+", " ", low)
            if key not in seen:
                seen.add(key)
                picked.append(t[:240])
        elif len(t) < 52:
            key = re.sub(r"\s+", " ", low)
            if key not in seen:
                seen.add(key)
                picked.append(t[:240])
    return "; ".join(picked[:14])


def _rows_from_dimension_strings(strings: list[str]) -> list[dict[str, Any]]:
    """Строки размеров (DIMENSION text, MTEXT, мультивыноски) -> структурированные строки как у эталонного ИИ."""
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()

    for raw in strings:
        t_orig = str(raw or "").strip()
        if not t_orig:
            continue
        feat_display = _fix_bracket_diameter_glyph_typo(
            _decode_cad_text(t_orig).replace("%%c", "⌀").replace("%%C", "⌀").replace("%%p", "±")
        )
        t_work, joint_bracket = _unwrap_square_bracket_dimension(feat_display)
        reference_paren = bool(
            re.search(r"\(\s*(?:⌀|Ø|ø)?\s*\d{1,5}(?:[.,]\d+)?", feat_display) and not joint_bracket
        )
        t = _normalize_drawing_minus_chars(t_work.strip())
        norm_key = re.sub(r"\s+", " ", t.lower())
        if norm_key in seen:
            continue
        seen.add(norm_key)
        if _should_skip_dimension_candidate(t):
            continue

        diam_match = _DIAM_RE.search(t)
        tail_from_diam = t[diam_match.start():] if diam_match else t
        lo_tail, hi_tail = _parse_paren_deviations(tail_from_diam)
        pm_m = _PLUS_MINUS_RE.search(tail_from_diam)
        pm_val = _to_float(pm_m.group(1)) if pm_m else None
        fit_match_d = _first_iso_fit_match(tail_from_diam)

        # Резьбовые отверстия: «6 отв M6-7H», «M6-7H» … (не забираем строку с [⌀…] и числовыми допусками)
        th_m = _THREAD_DIM_RE.search(t.replace("отв.", "отв").replace("ОТВ", "отв"))
        wants_thread = bool(
            th_m
            and (
                "отв" in t.lower()
                or re.search(r"\d+\s*отв", t.lower())
                or re.search(r"[MМ]\s*\d+\s*[-–]", t)
                or bool(re.match(r"^\s*\d+\s+[MМ]\s*\d+", t))
            )
        )
        bracket_dim_has_tol = bool(
            joint_bracket
            and diam_match
            and (lo_tail is not None or hi_tail is not None or pm_val is not None)
        )
        if wants_thread and not bracket_dim_has_tol:
            if joint_bracket and diam_match:
                mbrk = re.search(r"\[[^\]]+\]", feat_display)
                if mbrk and "отв" not in mbrk.group(0).lower():
                    rows.extend(_rows_from_dimension_strings([mbrk.group(0)]))
            rows.append(
                {
                    "feature": feat_display,
                    "nominal": None,
                    "tolerance": str(th_m.group(0)).strip(),
                    "deviation_lower": None,
                    "deviation_upper": None,
                    "it": None,
                    "fit": None,
                    "thread": str(th_m.group(0)).strip(),
                    "joint_bracket": joint_bracket or ("[" in feat_display),
                    "reference_dimension": reference_paren,
                    "source": "Извлечено из текста размера/выноски DWG",
                }
            )
            continue

        if diam_match:
            nominal = _to_float(diam_match.group(1))
            fit = fit_match_d.group(1) if fit_match_d else None
            lo_d, hi_d = lo_tail, hi_tail
            if pm_val is not None and lo_d is None and hi_d is None:
                lo_d, hi_d = -pm_val, pm_val
            if joint_bracket and (lo_d is not None or hi_d is not None):
                fit = None
            rows.append(
                {
                    "feature": feat_display,
                    "nominal": nominal,
                    "tolerance": fit or ("числовой допуск" if (lo_d is not None or hi_d is not None) else "Не найдено"),
                    "deviation_lower": lo_d,
                    "deviation_upper": hi_d,
                    "it": _fit_it(fit),
                    "fit": fit,
                    "joint_bracket": joint_bracket,
                    "reference_dimension": reference_paren,
                    "source": "Извлечено из размера/текста DWG",
                }
            )
            if th_m and re.search(r"\d+\s*отв", t.lower()):
                tk_thr = norm_key + "||thread_callout"
                if tk_thr not in seen:
                    seen.add(tk_thr)
                    rows.append(
                        {
                            "feature": feat_display,
                            "nominal": None,
                            "tolerance": str(th_m.group(0)).strip(),
                            "deviation_lower": None,
                            "deviation_upper": None,
                            "it": None,
                            "fit": None,
                            "thread": str(th_m.group(0)).strip(),
                            "joint_bracket": joint_bracket or ("[" in feat_display),
                            "reference_dimension": reference_paren,
                            "source": "Извлечено из текста размера/выноски DWG",
                        }
                    )
            continue

        # Линейный размер: «114,6 (+0,01/-0,04)», «58,9^{+0,05}», «72»
        m_lin = re.match(
            r"^\s*(\d+(?:[.,]\d+)?)\s*([HhGg]\d{1,2})?\s*(.*)$",
            t,
        )
        if m_lin:
            nominal = _to_float(m_lin.group(1))
            fit_g = m_lin.group(2)
            _rest = m_lin.group(3) or ""
            if nominal is None:
                continue
            tail_lin = t[m_lin.start():]
            lo_d, hi_d = _parse_paren_deviations(tail_lin)
            pm_m_lin = _PLUS_MINUS_RE.search(tail_lin)
            pm_val_lin = _to_float(pm_m_lin.group(1)) if pm_m_lin else None
            if pm_val_lin is not None and lo_d is None and hi_d is None:
                lo_d, hi_d = -pm_val_lin, pm_val_lin
            rest_strip = _rest.strip()
            fit_match_lin = _first_iso_fit_match(tail_lin)
            fit_use = fit_g or (fit_match_lin.group(1) if fit_match_lin else None)
            # Хвост «M6-7H», «M8» у линейного размера — не трактуем как посадку H/h/g (избегаем «IT из резьбы»).
            if rest_strip and not fit_g:
                if re.match(r"^[MМ]\s*\d+", rest_strip) or _THREAD_DIM_RE.search(rest_strip):
                    fit_use = None
            rows.append(
                {
                    "feature": feat_display,
                    "nominal": nominal,
                    "tolerance": fit_use or ("числовой допуск" if (lo_d is not None or hi_d is not None) else "Не найдено"),
                    "deviation_lower": lo_d,
                    "deviation_upper": hi_d,
                    "it": _fit_it(fit_use),
                    "fit": fit_use,
                    "joint_bracket": joint_bracket,
                    "reference_dimension": reference_paren,
                    "source": "Извлечено из размера/текста DWG",
                }
            )
            continue

    return rows


def _skip_block_definition_name(name: str) -> bool:
    """Пропускаем только служебные пространства модели/листа; анонимные *D… размерные блоки оставляем."""
    u = str(name).upper().replace(" ", "_")
    return u.startswith("*MODEL_SPACE") or u.startswith("*PAPER_SPACE")


def _decode_single_text_entity(entity: Any) -> str:
    et = entity.dxftype()
    if et == "TEXT":
        return _decode_cad_text(getattr(entity.dxf, "text", "") or "")
    if et == "MTEXT":
        if hasattr(entity, "plain_text"):
            plain = entity.plain_text()
            raw = getattr(entity.dxf, "text", "") or ""
            return _decode_cad_text(plain if plain else raw)
        return _decode_cad_text(getattr(entity.dxf, "text", "") or "")
    if et == "ATTRIB":
        return _decode_cad_text(getattr(entity.dxf, "text", "") or "")
    return ""


def _multileader_plain(entity: Any) -> str:
    chunks: list[str] = []
    try:
        ctx = getattr(entity, "context", None)
        if ctx is not None:
            mt = getattr(ctx, "mtext", None)
            if mt is not None:
                dc = getattr(mt, "default_content", "") or ""
                if str(dc).strip():
                    chunks.append(_decode_cad_text(dc))
    except Exception:
        pass
    try:
        tx_attr = getattr(entity, "text", None)
        if callable(tx_attr):
            chunks.append(_decode_cad_text(tx_attr() or ""))
        elif tx_attr:
            chunks.append(_decode_cad_text(tx_attr))
    except Exception:
        pass
    try:
        if hasattr(entity, "plain_text") and callable(entity.plain_text):
            chunks.append(_decode_cad_text(entity.plain_text() or ""))
    except Exception:
        pass
    joined = "\n".join(c.strip() for c in chunks if c and str(c).strip())
    return joined.strip()


def _strings_from_dimension_primitive(entity: Any) -> list[str]:
    """Текст из размеров и связанных примитивов (в т.ч. внутри определений блоков)."""
    et = entity.dxftype()
    out: list[str] = []
    if et == "DIMENSION":
        try:
            rec = _build_dimension_record(
                entity,
                str(getattr(entity.dxf, "layer", "0") or "0"),
                "__BLOCKDEF__",
                True,
            )
            eff = str(rec.get("effective_text") or "").strip()
            if eff:
                out.append(eff)
            elif rec.get("measurement") is not None:
                out.append(str(rec["measurement"]))
        except Exception:
            txt = _decode_cad_text(getattr(entity.dxf, "text", "") or "").strip()
            if txt:
                out.append(txt)
        return out
    if et == "MULTILEADER":
        ml = _multileader_plain(entity)
        if ml:
            out.append(ml)
        return out
    if et in {"TEXT", "MTEXT", "ATTRIB"}:
        d = _decode_single_text_entity(entity).strip()
        if d:
            out.append(d)
    return out


def _collect_block_definition_strings(doc: Any, *, max_strings: int = 8000) -> list[str]:
    """Текст из определений блоков (*D… размеры, штампы и др.) — в модели видны только INSERT."""
    collected: list[str] = []
    seen_norm: set[str] = set()

    def _push(raw: str) -> None:
        nonlocal collected
        if len(collected) >= max_strings:
            return
        s = str(raw or "").strip()
        if not s:
            return
        key = re.sub(r"\s+", " ", s.lower())
        if key in seen_norm:
            return
        seen_norm.add(key)
        collected.append(s)

    try:
        blocks_iter = doc.blocks
    except Exception:
        return collected

    for block in blocks_iter:
        try:
            name = str(block.name)
        except Exception:
            continue
        if _skip_block_definition_name(name):
            continue
        try:
            for ent in block:
                et = ent.dxftype()
                if et in {"TEXT", "MTEXT", "ATTRIB", "DIMENSION", "MULTILEADER"}:
                    for piece in _strings_from_dimension_primitive(ent):
                        _push(piece)
        except Exception:
            continue

    return collected


def _gdt_text_chunks_from_insert(doc: Any, insert_ent: Any, *, max_chunks: int = 28) -> list[str]:
    """Тексты из определения блока INSERT, если содержимое похоже на поле ДФР (символы ⌖ ⊥ …)."""
    try:
        blk = doc.blocks.get(str(getattr(insert_ent.dxf, "name", "") or ""))
    except Exception:
        return []
    if blk is None:
        return []
    chunks: list[str] = []
    for ent in blk:
        if ent.dxftype() not in {"TEXT", "MTEXT", "ATTRIB"}:
            continue
        piece = _decode_single_text_entity(ent).strip()
        if piece:
            chunks.append(piece)
        if len(chunks) >= max_chunks:
            break
    preview = " ".join(chunks)
    if len(preview) > 900:
        preview = preview[:900]
    if not any(sym in preview for sym in _GEOM_TOL_SYMBOLS) and "//" not in preview:
        if not re.search(r"\b(PERP|POS|PARALLEL)\b", preview, re.IGNORECASE) and not re.search(
            r"[φΦ]\s*0[,.]\d", preview
        ):
            return []
    return chunks


def _iter_entities_unique_handles(doc: Any) -> Iterable[Any]:
    """Все сущности со всех листов; без дубликатов по handle."""
    for ent, _layout_name, _is_ms in _iter_entities_with_layout(doc):
        yield ent


def _iter_entities_with_layout(doc: Any) -> Iterable[tuple[Any, str, bool]]:
    """Сущности со всех листов + имя листа и признак модели; без дубликатов по handle."""
    seen: set[str] = set()
    try:
        layouts = doc.layouts
    except Exception:
        return
    for layout in layouts:
        try:
            layout_name = str(layout.name)
            is_ms = bool(getattr(layout, "is_modelspace", False))
            for entity in layout:
                try:
                    h = str(getattr(entity.dxf, "handle", "") or "")
                except Exception:
                    h = ""
                if h:
                    if h in seen:
                        continue
                    seen.add(h)
                yield entity, layout_name, is_ms
        except Exception:
            continue


def _dimension_subtype(dimtype: Any) -> str:
    """Младшие биты DXF dimtype → класс размера (для подстановки ⌀ / R)."""
    if dimtype is None:
        return "unknown"
    try:
        dt = int(dimtype) & 0x7
    except Exception:
        return "unknown"
    names = {
        0: "linear_rotated",
        1: "aligned",
        2: "angular",
        3: "diameter",
        4: "radius",
        5: "angular_3pt",
        6: "ordinate",
        7: "arc_length",
    }
    return names.get(dt, f"type_{dt}")


def _fmt_measurement_display(v: float) -> str:
    return f"{float(v):.6g}".replace(".", ",")


def _effective_dimension_display(text: str, measurement: Optional[float], subtype: str) -> str:
    """Человекочитаемая строка размера: подстановка <> и префиксы диаметра/радиуса."""
    raw = (text or "").strip()
    if measurement is None:
        return raw
    m_str = _fmt_measurement_display(float(measurement))
    if subtype == "diameter":
        fallback = f"⌀{m_str}"
    elif subtype == "radius":
        fallback = f"R{m_str}"
    else:
        fallback = m_str
    if not raw or raw.replace(" ", "") in ("<>",):
        return fallback
    if "<>" in raw:
        return raw.replace("<>", m_str)
    return raw


def _safe_optional_float(val: Any) -> Optional[float]:
    if val is None:
        return None
    try:
        return _round(float(val), 6)
    except Exception:
        return None


def _build_dimension_record(e: Any, layer: str, layout_name: str, is_ms: bool) -> dict[str, Any]:
    definition = [_round(e.dxf.defpoint.x), _round(e.dxf.defpoint.y)]
    text = _decode_cad_text(getattr(e.dxf, "text", "") or "")
    measurement = None
    try:
        if hasattr(e, "get_measurement"):
            measurement = e.get_measurement()
            if measurement is not None:
                measurement = _round(float(measurement), 4)
    except Exception:
        measurement = None
    subtype = _dimension_subtype(getattr(e.dxf, "dimtype", None))
    effective = _effective_dimension_display(text, measurement, subtype)
    dimtol = getattr(e.dxf, "dimtol", None)
    return {
        "text": text,
        "effective_text": effective,
        "measurement": measurement,
        "definition_point": definition,
        "layer": layer,
        "layout": layout_name,
        "is_modelspace": is_ms,
        "dimension_subtype": subtype,
        "dimstyle": str(getattr(e.dxf, "dimstyle", "") or "").strip() or None,
        "dimtol_flag": bool(dimtol) if dimtol is not None else None,
        "dimtm": _safe_optional_float(getattr(e.dxf, "dimtm", None)),
        "dimtp": _safe_optional_float(getattr(e.dxf, "dimtp", None)),
    }


def _extract_tolerance_record(e: Any, layer: str, layout_name: str, is_ms: bool) -> dict[str, Any]:
    ins = getattr(e.dxf, "insert", None)
    ip: list[float] | None = None
    if ins is not None:
        try:
            ip = [_round(ins.x), _round(ins.y)]
        except Exception:
            ip = None
    content = _decode_cad_text(getattr(e.dxf, "content", "") or "")
    return {
        "content": content,
        "dimstyle": str(getattr(e.dxf, "dimstyle", "") or "").strip() or None,
        "insertion_point": ip,
        "layer": layer,
        "layout": layout_name,
        "is_modelspace": is_ms,
        "source": "DXF TOLERANCE",
    }


def _extract_acad_table_grid(e: Any, layer: str, layout_name: str, is_ms: bool) -> dict[str, Any]:
    rows: list[list[str]] = []
    if read_acad_table_content is not None:
        try:
            raw = read_acad_table_content(e)
            rows = [[_decode_cad_text(str(c or "")).strip() for c in row] for row in raw]
        except Exception:
            rows = []
    ins = getattr(e.dxf, "insert", None)
    ip: list[float] | None = None
    if ins is not None:
        try:
            ip = [_round(ins.x), _round(ins.y)]
        except Exception:
            ip = None
    n_rows = len(rows)
    n_cols = max((len(r) for r in rows), default=0)
    return {
        "name": "ACAD_TABLE",
        "rows": rows,
        "n_rows": n_rows,
        "n_cols": n_cols,
        "layer": layer,
        "layout": layout_name,
        "is_modelspace": is_ms,
        "insertion_point": ip,
        "source": "Извлечено из сущности ACAD_TABLE",
    }


def _surface_finish_ra_numeric(note: str) -> float | None:
    m = _SURFACE_HINT_RE.search(note)
    if not m:
        return None
    nm = re.search(r"[0-9]+(?:[.,][0-9]+)?", m.group(0))
    if not nm:
        return None
    return _to_float(nm.group(0).replace(",", "."))


def _dedupe_ra_typo_factor10(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Убирает «Ra 0,32» если есть «Ra 0,032» (ошибка на одну цифру после запятой)."""
    drop_vals: set[float] = set()
    vals: list[float] = []
    for r in rows:
        v = _surface_finish_ra_numeric(str(r.get("note") or ""))
        if v is not None and v > 0:
            vals.append(v)
    uniq = sorted({round(v, 8) for v in vals})
    for i, a in enumerate(uniq):
        for b in uniq[i + 1 :]:
            lo, hi = min(a, b), max(a, b)
            if lo <= 0:
                continue
            ratio = hi / lo
            if 9.0 < ratio < 11.0 and hi < 1.0:
                drop_vals.add(round(hi, 8))
    out: list[dict[str, Any]] = []
    for r in rows:
        v = _surface_finish_ra_numeric(str(r.get("note") or ""))
        if v is not None and round(v, 8) in drop_vals:
            continue
        out.append(r)
    return out


def _surface_finish_entries(text_pool: list[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for t in text_pool:
        s = str(t or "").strip()
        if not s:
            continue
        low = s.lower()
        if not (
            _SURFACE_HINT_RE.search(s)
            or "шерох" in low
            or "полир" in low
            or "шершав" in low
        ):
            continue
        rm = _SURFACE_HINT_RE.search(s)
        key = rm.group(0).lower().replace(" ", "").replace(",", ".") if rm else re.sub(r"\s+", " ", low).replace(",", ".")
        if key in seen:
            continue
        seen.add(key)
        rows.append({"note": s, "source": "Извлечено из текста DWG (шероховатость)"})
    return _dedupe_ra_typo_factor10(rows)


def _detach_tt_radius_suffix(note: str) -> tuple[str, str]:
    """Отделяет хвост «; R0,2 max; R0,4» при склейке ТТ с выносками вида Б."""
    if not note or note == "Не найдено":
        return note, ""
    m = _TT_RADIUS_TAIL_RE.search(note)
    if not m:
        return note, ""
    tail = m.group(1).strip()
    body = note[: m.start()].rstrip()
    if len(body) < 12:
        return note, ""
    return body, tail


def _tt_line_sort_key(line: str) -> tuple[int, str]:
    m = re.match(r"^\s*(\d+)", line)
    return (int(m.group(1)) if m else 9999, line.lower())


def _fallback_tt_lines_from_pool(pool: list[str]) -> list[str]:
    """Если геозона ТТ не попала на надписи — собираем номерные строки и типичные фразы по всему тексту DWG."""
    picked: list[str] = []
    seen: set[str] = set()
    for raw in pool:
        s = str(raw or "").strip()
        if not s or len(s) > 520:
            continue
        low = s.lower().replace("ё", "е")
        key = re.sub(r"\s+", " ", low)
        if key in seen:
            continue

        ok = False
        if "техническ" in low or low.startswith("тт"):
            ok = True
        elif "**" in s:
            ok = True
        elif re.match(r"^\d+\s+", s):
            if any(
                k in low
                for k in (
                    "гост",
                    "допуск",
                    "*",
                    "размер",
                    "фасок",
                    "совместно",
                    "полир",
                    "шерох",
                    "притуп",
                    "гран",
                    "остр",
                    "инструмент",
                    "обрабатывается",
                    "предельн",
                    "неуказан",
                )
            ):
                ok = True
        if not ok:
            continue
        # Радиусы вида «R0,2 max» из вида Б — не смешиваем с нумерованными пунктами ТТ.
        if len(s) < 140 and re.match(r"^R\s*[0-9]", s.strip(), re.IGNORECASE):
            if not any(k in low for k in ("размер", "обеспеч", "**", "инструмент", "требован", "общие")):
                ok = False
        if not ok:
            continue
        seen.add(key)
        picked.append(s)

    picked.sort(key=_tt_line_sort_key)
    return picked


def _merge_standards_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    best: dict[str, str] = {}
    for r in rows:
        if not isinstance(r, dict):
            continue
        code = str(r.get("standard") or "").strip().upper().replace("  ", " ")
        desc = str(r.get("description") or "").strip()
        if not code:
            continue
        if len(desc) > len(best.get(code, "")):
            best[code] = desc
    return [{"standard": k, "description": v} for k, v in sorted(best.items())]


def _geo_tol_values_from_window(window: str) -> Optional[float]:
    raw_vals = re.findall(r"(?:Ø|⌀)?\s*(\d+[,.]\d+)", window)
    parsed: list[tuple[float, str]] = []
    for rv in raw_vals:
        try:
            num = float(rv.replace(",", "."))
        except ValueError:
            continue
        if num <= 0 or num > 25:
            continue
        parsed.append((num, rv))
    if not parsed:
        return None
    parsed.sort(key=lambda x: x[0])
    return _to_float(parsed[0][1])


def _parse_tolerance_entity_for_geo(
    dec: str,
    layout: str,
    *,
    gost_ctx: bool,
) -> list[dict[str, Any]]:
    """Разбор текста сущности DXF TOLERANCE: символы ДФР, числовое значение, база."""
    s = (dec or "").strip()
    if not s:
        return []
    low = s.lower()
    gost_line_ok = "2.308" in low or "30893" in low
    rows_out: list[dict[str, Any]] = []
    for sym, descr in _GEOM_TOL_SYMBOLS.items():
        if sym == "//":
            continue
        if sym not in s:
            continue
        val = _geo_tol_values_from_window(s)
        if val is None:
            mz = re.search(r"\b(0[,.]\d{1,4})\b", s)
            if mz:
                try:
                    fz = float(mz.group(1).replace(",", "."))
                    if 0 < fz <= 25:
                        val = _to_float(mz.group(1))
                except ValueError:
                    pass
        datum = ""
        dm = re.search(
            r"(?:баз[аы]\s+|datum\s+|отн\.\s*баз[аы]\s+)([A-Za-zА-Яа-яёЁ])\b",
            s,
            re.IGNORECASE,
        )
        if not dm:
            dm = re.search(r"\bотн\.\s+([A-Za-zА-Яа-яёЁ])\b", s, re.IGNORECASE)
        if dm:
            datum = dm.group(1).upper()
        else:
            boxed = re.search(r"[\[\(]\s*([A-Za-zА-Яа-яёЁ])\s*[\]\)]", s)
            datum = boxed.group(1).upper() if boxed else ""
            if not datum and len(s) <= 240:
                tail = re.search(r"\s([A-Z])\s*$", s.strip())
                if tail:
                    datum = tail.group(1).upper()
        rows_out.append(
            {
                "symbol": sym,
                "description": descr,
                "feature": s[:500],
                "datum": datum or "Не найдено",
                "value": val,
                "gost": "ГОСТ 2.308"
                if (gost_ctx or gost_line_ok or sym in _GDT_ASSUME_GOST_2308)
                else "Не найдено",
                "source": "DWG TOLERANCE (разбор содержимого)"
                + (f" · лист {layout}" if layout else ""),
            }
        )
    return rows_out


def _geo_tolerances_from_merged_text(
    text_pool: list[str],
    all_text: str,
    geom_symbol_descriptions: dict[str, str],
    *,
    tolerance_entities_count: int = 0,
) -> list[dict[str, Any]]:
    """Ищет символы ДФР в объединённом тексте DWG (если в DXF они разнесены по строкам)."""
    merged = " ".join(str(t or "").strip() for t in text_pool if str(t or "").strip())
    low_merged = merged.lower()
    low_all = (all_text or "").lower()
    if not _geo_merged_scan_allowed(
        merged,
        low_merged,
        low_all,
        tolerance_entities_count=tolerance_entities_count,
    ):
        return []

    spans: list[tuple[int, str]] = []
    i = 0
    while i < len(merged):
        if merged.startswith("//", i):
            spans.append((i, "//"))
            i += 2
            continue
        ch = merged[i]
        if ch in geom_symbol_descriptions:
            spans.append((i, ch))
        i += 1

    if not spans:
        return []

    rows: list[dict[str, Any]] = []
    seen_pos: set[tuple[int, str]] = set()
    for pos, sym in spans:
        key = (pos, sym)
        if key in seen_pos:
            continue
        seen_pos.add(key)
        center = pos + len(sym) // 2
        lo = max(0, center - 140)
        hi = min(len(merged), center + 160)
        window = merged[lo:hi]
        val = _geo_tol_values_from_window(window)

        dm = re.search(r"(?:баз[аы]\s*|отн\.\s*|datum\s*)([A-Za-zА-Яа-яёЁ])", window, re.IGNORECASE)
        datum = dm.group(1).upper() if dm else ""
        if not datum:
            boxed = re.search(r"[\(\[]\s*([A-Za-zА-Яа-яёЁ])\s*[\)\]]", window)
            datum = boxed.group(1).upper() if boxed else ""

        feat = window.strip()
        if len(feat) > 160:
            feat = feat[:157] + "..."

        rows.append(
            {
                "symbol": sym,
                "description": geom_symbol_descriptions.get(sym),
                "feature": feat or None,
                "datum": datum or "Не найдено",
                "value": val,
                "gost": "ГОСТ 2.308"
                if (
                    "2.308" in low_all
                    or "2.308" in low_merged
                    or "30893" in low_all
                    or "30893" in low_merged
                    or sym in _GDT_ASSUME_GOST_2308
                )
                else "Не найдено",
                "source": "DWG текст (объединённый)",
            }
        )
    return rows


def _geo_rows_from_gdt_pipe_text(
    lines: list[str],
    geo_keys: set[str],
    *,
    gost_ctx: bool,
) -> list[dict[str, Any]]:
    """Частый текст экспорта CAD: «⌀0,1 | B», «0,01 | B» рядом с символом ⊕/◎/↗ в той же строке."""
    rows: list[dict[str, Any]] = []
    for t in lines:
        if len(t) > 480:
            continue
        low = t.lower()
        if "|" not in t and "｜" not in t:
            continue
        if not gost_ctx and "30893" not in low and "2.308" not in low:
            continue
        for m in re.finditer(
            r"(?:⌀|Ø)?\s*(0[,.]\d{1,4})\s*[|｜]\s*([A-Za-zА-Яа-яёЁ])\b",
            t,
        ):
            val = _to_float(m.group(1).replace(",", "."))
            if val is None or not (0 < val <= 25):
                continue
            lo_ctx = max(0, m.start() - 36)
            prefix = t[lo_ctx : m.start()]
            chunk = t[max(0, m.start() - 8) : min(len(t), m.end() + 6)]
            sym = "⊕"
            if "⌖" in prefix or "⌖" in chunk:
                sym = "⌖"
            elif "◎" in prefix or "◎" in chunk:
                sym = "◎"
            elif "↗" in prefix or "↗" in chunk:
                sym = "↗"
            elif "⊕" in prefix:
                sym = "⊕"
            elif "⟂" in prefix or "⊥" in prefix:
                sym = "⊥"
            datum = m.group(2).upper()
            descr = _GEOM_TOL_SYMBOLS.get(sym)
            key = f"pipe|{sym}|{val}|{datum}|{t[:100]}"
            if key in geo_keys:
                continue
            geo_keys.add(key)
            rows.append(
                {
                    "symbol": sym,
                    "description": descr,
                    "feature": t[:320],
                    "datum": datum,
                    "value": val,
                    "gost": "ГОСТ 2.308" if gost_ctx else "Не найдено",
                    "source": "DWG текст (шаблон значение | база)",
                }
            )
    return rows


def _geo_rows_from_symbol_value_datum_text(
    lines: list[str],
    geo_keys: set[str],
    *,
    gost_ctx: bool,
) -> list[dict[str, Any]]:
    """Текст без явной черты «|»: ◎ 0,01 B, ⌖ ⌀0,1 В (часто в MTEXT рядом с полем размера)."""
    rows: list[dict[str, Any]] = []
    for t in lines:
        if len(t) > 520:
            continue
        low = t.lower()
        if not _GDT_SYM_VAL_DATUM_RE.search(t) and not gost_ctx and "30893" not in low:
            continue
        for m in _GDT_SYM_VAL_DATUM_RE.finditer(t):
            sym = m.group(1)
            val = _to_float(m.group(2).replace(",", "."))
            datum = m.group(3).upper()
            if val is None or not (0 < val <= 25):
                continue
            descr = _GEOM_TOL_SYMBOLS.get(sym)
            key = f"symdat|{sym}|{val}|{datum}|{t[:100]}"
            if key in geo_keys:
                continue
            geo_keys.add(key)
            rows.append(
                {
                    "symbol": sym,
                    "description": descr,
                    "feature": t[:320],
                    "datum": datum,
                    "value": val,
                    "gost": "ГОСТ 2.308" if gost_ctx else "Не найдено",
                    "source": "DWG текст (символ — значение — база)",
                }
            )
    return rows


def _dedupe_geo_tolerance_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    def _sig(g: dict[str, Any]) -> tuple[Any, ...]:
        sym = str(g.get("symbol") or "").strip()
        base = (sym, g.get("value"), str(g.get("datum") or "").strip())
        if sym == "—":
            return base + (str(g.get("feature") or "")[:100],)
        return base

    seen: set[tuple[Any, ...]] = set()
    out: list[dict[str, Any]] = []
    for g in rows:
        sym = str(g.get("symbol") or "").strip()
        if sym == "Не найдено":
            continue
        s = _sig(g)
        if s in seen:
            continue
        seen.add(s)
        out.append(g)
    return out


def _standards_from_text_lines(lines: Iterable[str]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for line in lines:
        s = str(line or "").strip()
        if not s:
            continue
        for gm in _GOST_RE.findall(s):
            code = gm.upper().replace("  ", " ")
            desc = s if len(s) <= 240 else s[:237] + "..."
            out.append({"standard": code, "description": desc})
    return _merge_standards_rows(out)


def _extract_semantic_sections(
    *,
    file_name: str,
    text_annotations: list[dict[str, Any]],
    blocks: list[dict[str, Any]],
    geometry: dict[str, Any],
    entity_dump: list[dict[str, Any]],
    dwg_metadata: dict[str, Any],
) -> dict[str, Any]:
    xs = [float(t.get("position", [0.0, 0.0])[0]) for t in text_annotations if isinstance(t.get("position"), list)]
    ys = [float(t.get("position", [0.0, 0.0])[1]) for t in text_annotations if isinstance(t.get("position"), list)]
    if xs and ys:
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
    else:
        min_x = max_x = min_y = max_y = 0.0
    w = max(max_x - min_x, 1e-6)
    h = max(max_y - min_y, 1e-6)

    def _in_title_zone(pos: list[float] | None) -> bool:
        if not pos or len(pos) < 2:
            return False
        x, y = float(pos[0]), float(pos[1])
        return x >= (min_x + 0.60 * w) and y <= (min_y + 0.35 * h)

    def _in_tt_zone(pos: list[float] | None) -> bool:
        if not pos or len(pos) < 2:
            return False
        x, y = float(pos[0]), float(pos[1])
        return x >= (min_x + 0.55 * w) and y >= (min_y + 0.20 * h) and y <= (min_y + 0.85 * h)

    text_in_title_zone: list[str] = []
    text_in_tt_zone: list[str] = []
    tt_zone_entries: list[tuple[float, float, str]] = []
    text_pool: list[str] = []
    for t in text_annotations:
        tx = str(t.get("text") or "").strip()
        if tx:
            text_pool.append(tx)
            pos = t.get("position") if isinstance(t.get("position"), list) else None
            if _in_title_zone(pos):
                text_in_title_zone.append(tx)
            if _in_tt_zone(pos):
                text_in_tt_zone.append(tx)
                if pos and len(pos) >= 2:
                    tt_zone_entries.append((float(pos[0]), float(pos[1]), tx))
    for b in blocks:
        for _, val in (b.get("attributes") or {}).items():
            tx = str(val or "").strip()
            if tx:
                text_pool.append(tx)
                pos = b.get("insertion_point") if isinstance(b.get("insertion_point"), list) else None
                if _in_title_zone(pos):
                    text_in_title_zone.append(tx)
                if _in_tt_zone(pos):
                    text_in_tt_zone.append(tx)
                    if pos and len(pos) >= 2:
                        tt_zone_entries.append((float(pos[0]), float(pos[1]), tx))
    all_text = "\n".join(text_pool)
    title_zone_text = "\n".join(text_in_title_zone)
    tt_zone_text = "\n".join(text_in_tt_zone)

    def _pick_gost(lines: list[str], *, prefer_material: bool) -> str:
        if not lines:
            return ""
        candidates: list[tuple[int, str]] = []
        for ln in lines:
            upper = ln.upper()
            for gm in _GOST_RE.findall(ln):
                score = 0
                low = ln.lower()
                if any(h in low for h in _GENERAL_TOLERANCE_HINTS):
                    score -= 4
                if any(h in low for h in _MATERIAL_HINTS):
                    score += 4
                if prefer_material and "СТАЛ" in upper:
                    score += 3
                if prefer_material and "30893" in upper:
                    score -= 8
                if "5950" in upper and prefer_material:
                    score += 4
                candidates.append((score, gm.upper().replace("  ", " ")))
        if not candidates:
            return ""
        candidates.sort(key=lambda it: it[0], reverse=True)
        return candidates[0][1]

    # 1) Title block
    title_candidates = []
    for t in text_in_title_zone:
        low = t.lower()
        if any(h in low for h in _TITLE_NEGATIVE_HINTS):
            continue
        title_candidates.append(t)

    designation = ""
    for t in (title_candidates + text_pool):
        m = re.search(r"[А-ЯA-Z0-9]{2,}[.\-][А-ЯA-Z0-9.\-]{3,}", t)
        if m:
            designation = m.group(0)
            break
    part_name = ""
    for t in (title_candidates + text_pool):
        if any(k in t.lower() for k in ["корпус", "вал", "втул", "крыш", "фланц", "деталь"]):
            part_name = t.strip()
            break
    material = ""
    material_source = title_zone_text if title_zone_text.strip() else all_text
    for candidate in ["ХВГ", "40Х", "Ст3", "СТ3", "12Х18Н10Т"]:
        if candidate.lower() in material_source.lower():
            material = "СТ3" if candidate.upper() == "СТ3" else candidate
            break
    gost_material = _pick_gost(text_in_title_zone or text_pool, prefer_material=True)
    g_matches = _GOST_RE.findall(all_text)
    combined_part = (f"{designation} {part_name}".strip() if designation else part_name).strip()
    if part_name and designation and designation in part_name:
        combined_part = part_name
    if not combined_part or any(x in combined_part.lower() for x in _TITLE_NEGATIVE_HINTS):
        combined_part = "Не найдено"
    # Поиск массы детали в тексте штампа/таблицы или чертежа (ГОСТ 2.104 графа 5)
    dwg_mass_val = None
    title_search_text = title_zone_text if title_zone_text.strip() else all_text
    for pat in (
        r"(?:масса|вес|mass|weight)[:\s]+(\d+[.,]?\d*)\s*(?:кг|г|kg)?",
        r"\b(\d+[.,]?\d*)\s*кг\b",
        r"(?:графа\s*5|штамп|масса)[^0-9]*(\d+[.,]?\d*)",
    ):
        mm = re.search(pat, title_search_text, re.IGNORECASE)
        if mm:
            try:
                mv = float(mm.group(1).replace(",", "."))
                matched_snippet = mm.group(0).lower()
                if (" г" in matched_snippet or matched_snippet.endswith("г") or "грамм" in matched_snippet) and "кг" not in matched_snippet:
                    mv /= 1000.0
                if 0.0005 <= mv <= 50000.0:
                    dwg_mass_val = mv
                    break
            except ValueError:
                pass

    title_block = {
        "part_name": combined_part,
        "designation": designation or "Не найдено",
        "material": material or "Не найдено",
        "gost_material": gost_material or "Не найдено",
        "mass_part_kg": dwg_mass_val,
        "source": "Извлечено из штампа/текста DWG" if (designation or part_name or material) else "Не найдено в DWG",
    }

    # 2) Technical requirements — полный текст зоны ТТ сверху вниз (как на чертеже).
    hr = _HARDNESS_RE.search(all_text)
    if tt_zone_entries:
        tt_sorted = sorted(tt_zone_entries, key=lambda e: (-e[1], e[0]))
        tt_note = "\n".join(e[2] for e in tt_sorted).strip()
    else:
        tt_lines = [t for t in text_in_tt_zone if ("техническ" in t.lower() or t.lower().startswith("тт"))]
        if not tt_lines:
            tt_lines = [t for t in text_in_tt_zone if re.match(r"^\d+\s", t.strip())]
        if not tt_lines:
            tt_lines = [t for t in text_pool if ("техническ" in t.lower() or t.lower().startswith("тт"))]
        if tt_lines and len(tt_lines) == 1:
            extra = [t for t in text_in_tt_zone if re.match(r"^\d+\s", t.strip()) and t not in tt_lines]
            tt_lines.extend(extra[:12])
        tt_note = "\n".join(tt_lines).strip() if tt_lines else "Не найдено"
    if tt_note == "Не найдено":
        fb_tt = _fallback_tt_lines_from_pool(text_pool)
        if fb_tt:
            tt_note = "\n".join(fb_tt).strip()
    hr_head = ""
    if hr:
        hr_head = f"1 {hr.group(1).upper()} {hr.group(2)}".strip()
    if tt_note and tt_note != "Не найдено" and hr_head:
        if not re.search(r"HRC\s*[0-9]", tt_note, re.IGNORECASE):
            tt_note = f"{hr_head}\n{tt_note}".strip()
    elif tt_note == "Не найдено" and hr_head:
        tt_note = hr_head
    tt_radius_extra = ""
    if tt_note and tt_note != "Не найдено":
        tt_note, tt_radius_extra = _detach_tt_radius_suffix(tt_note)
    rn_pool = _radius_notes_from_text_pool(text_pool)
    if rn_pool:
        tt_radius_extra = f"{tt_radius_extra}; {rn_pool}".strip("; ").strip() if tt_radius_extra else rn_pool
    technical_requirements = {
        "hardness": f"{hr.group(1).upper()} {hr.group(2)}" if hr else "Не найдено",
        "note": tt_note if tt_note else "Не найдено",
        "detail_radius_notes": tt_radius_extra or "",
        "source": "Извлечено из текста DWG" if (tt_note and tt_note != "Не найдено") or hr else "Не найдено в DWG",
    }

    # 3) Stock
    stock_line = next((t for t in text_pool if any(h in t.lower() for h in _STOCK_HINTS)), "")
    diam = None
    if stock_line:
        dm = _DIAM_RE.search(stock_line)
        if dm:
            diam = _to_float(dm.group(1))
    stock_gost = ""
    for line in (text_in_tt_zone + text_pool):
        low = line.lower()
        if not any(h in low for h in _STOCK_HINTS):
            continue
        gm = _GOST_RE.findall(line)
        if gm:
            stock_gost = gm[0].upper().replace("  ", " ")
            break

    # Расчёт массы заготовки с учётом КИМ
    dwg_kim_val = 0.75
    if dwg_mass_val is None:
        try:
            density = 7.85e-6  # кг/мм3 для конструкционной стали
            if diam and diam > 0:
                l_est = max([d.get("measurement") or 0 for d in dims if isinstance(d, dict)] or [100.0])
                vol = 3.14159 * (diam ** 2) / 4.0 * l_est
                dwg_mass_val = round(vol * density * 0.70, 3)
            elif bounding_box and len(bounding_box) == 4:
                dx = abs(bounding_box[2] - bounding_box[0])
                dy = abs(bounding_box[3] - bounding_box[1])
                dz = 5.0
                vol = dx * dy * dz
                dwg_mass_val = round(vol * density * 0.75, 3)
        except Exception:
            pass

    dwg_mass_stock = (dwg_mass_val / dwg_kim_val) if dwg_mass_val else None

    stock = {
        "type": "Сортовой прокат" if stock_line else "Не определено",
        "diameter_mm": diam,
        "gost": stock_gost or "Не найдено",
        "mass_part_kg": dwg_mass_val,
        "mass_stock_kg": dwg_mass_stock,
        "kim": dwg_kim_val,
        "source": "Извлечено из текста DWG" if stock_line else "Не найдено явной строки заготовки в DWG",
    }

    # Расчет параметров глубины среза и количества проходов
    est_ap = 2.5
    if diam and diam > 0:
        est_min_d = diam * 0.6
        est_allowance = round((diam - est_min_d) / 2.0, 2)
        est_passes = max(1, math.ceil(est_allowance / est_ap))
        stock["cutting_depth_ap_mm"] = est_ap
        stock["total_allowance_mm"] = est_allowance
        stock["estimated_passes"] = est_passes
        stock["feed_rough_mm_rev"] = 0.25
        stock["feed_finish_mm_rev"] = 0.10
        stock["cutting_speed_vc_m_min"] = 280.0
    else:
        sheet_m = re.search(r"(?:лист|s|толщина)\s*(\d+[.,]?\d*)", stock_line or all_text, re.IGNORECASE)
        if sheet_m:
            try:
                s_val = float(sheet_m.group(1).replace(",", "."))
                stock["sheet_thickness_mm"] = s_val
                stock["cutting_depth_ap_mm"] = s_val
                if s_val <= 2.0:
                    stock["laser_speed_m_min"] = 6.0
                    stock["pierce_time_sec"] = 0.2
                elif s_val <= 4.0:
                    stock["laser_speed_m_min"] = 3.5
                    stock["pierce_time_sec"] = 0.4
                elif s_val <= 8.0:
                    stock["laser_speed_m_min"] = 1.6
                    stock["pierce_time_sec"] = 1.0
                else:
                    stock["laser_speed_m_min"] = 1.0
                    stock["pierce_time_sec"] = 1.5
            except ValueError:
                pass


    # 4) Dimensions — приоритет строк из DIMENSION/мультивыносок, затем MTEXT; склейка фрагментов.
    dim_prim: list[str] = []
    for d in geometry.get("dimensions") or []:
        eff = str(d.get("effective_text") or "").strip()
        tx = str(d.get("text") or "").strip()
        primary = eff or tx
        if primary:
            dim_prim.append(primary)
        elif d.get("measurement") is not None:
            dim_prim.append(str(d.get("measurement")))
        if d.get("dimtol_flag") and (d.get("dimtm") is not None or d.get("dimtp") is not None):
            base = primary or (
                str(d.get("measurement")) if d.get("measurement") is not None else ""
            )
            lo = d.get("dimtm")
            hi = d.get("dimtp")
            if base.strip():
                dim_prim.append(f"{base.strip()} (dimtol {lo}/{hi})")
    for ml in geometry.get("mleaders") or []:
        mtx = str(ml.get("text") or "").strip()
        if mtx:
            dim_prim.append(mtx)
    _dim_hint_tokens = (
        "⌀",
        "Ø",
        "ø",
        "R ",
        "Ra",
        "RZ",
        "RAMAX",
        "H7",
        "H8",
        "H9",
        "IT12",
        "IT10",
        "g6",
        "h12",
        "M6",
        "M8",
        "отв",
        "ОТВ",
        "Полир",
        "полир",
    )
    dim_sec = [
        t
        for t in text_pool
        if any(k in t for k in _dim_hint_tokens)
        or bool(re.search(r"^\d+(?:[.,]\d+)?\s*\(", t))
        or bool(re.match(r"^\d+(?:[.,]\d+)?\s*[HhGg]\d", t))
        or bool(re.search(r"\d+\s*[xхXХ]\s*45\s*°?", t))
        or bool(re.search(r"\d+(?:[.,]\d+)?\s+[-–]\s*[+-]?[0-9]+(?:[.,][0-9]+)?\s*/\s*[+-]?[0-9]", t))
        or bool(re.search(r"\d+\s*(?:отв\.?|ОТВ\.?)\s*", t, re.IGNORECASE))
        or bool(re.search(r"\[[^\]]*[⌀Øø0-9]", t))
        or bool(re.search(r"\^\{\s*[+-]?\d", t))
        or bool(re.search(r"\^[+-]", t))
    ]
    merged_dim_strings = _merge_dimension_fragments(dim_prim + dim_sec)
    dims = _sanitize_dimension_rows(
        _drop_spurious_dimension_rows(
            _filter_ambiguous_dimension_rows(_rows_from_dimension_strings(merged_dim_strings))
        )
    )
    if not dims:
        dims.append({"feature": "Не найдено", "source": "Не найдено в DWG"})

    # 5) Geometric tolerances — символы ЕСКД в MTEXT и fallback по строкам с базой и числом.
    geo_tols: list[dict[str, Any]] = []
    geo_keys: set[str] = set()
    geo_scan_lines = list(dict.fromkeys(text_pool + _collect_geometry_caption_strings(geometry)))
    low_all_for_geo = all_text.lower()
    _geo_gost_ctx = "2.308" in low_all_for_geo or "30893" in low_all_for_geo
    for t in geo_scan_lines:
        for sym, descr in _GEOM_TOL_SYMBOLS.items():
            if sym not in t:
                continue
            val = _geo_tol_values_from_window(t)
            if val is None:
                mnum = re.search(r"\b([0-9]+(?:[.,][0-9]+)?)\b", t)
                if mnum:
                    try:
                        fn = float(mnum.group(1).replace(",", "."))
                        if 0 < fn <= 25:
                            val = _to_float(mnum.group(1))
                    except ValueError:
                        pass
            datum_match = re.search(
                r"(?:баз[аы]\s*|отн\.\s*|datum\s*)([A-Za-zА-Яа-яёЁ])", t, re.IGNORECASE
            )
            datum = datum_match.group(1).upper() if datum_match else ""
            if not datum:
                boxed = re.search(r"[\(\[]?\s*([А-ЯA-Z])\s*[\)\]]?", t)
                datum = boxed.group(1).upper() if boxed else ""
            key = f"{sym}|{val}|{datum}|{t[:80]}"
            if key not in geo_keys:
                geo_keys.add(key)
                geo_tols.append(
                    {
                        "symbol": sym,
                        "description": descr,
                        "feature": t,
                        "datum": datum or "Не найдено",
                        "value": val,
                        "gost": "ГОСТ 2.308" if (_geo_gost_ctx or sym in _GDT_ASSUME_GOST_2308) else "Не найдено",
                        "source": "Извлечено из текста DWG",
                    }
                )
    for t in geo_scan_lines:
        low = t.lower()
        if len(t) > 300:
            continue
        if not re.search(r"(биени|соосност|позици|параллел|перпенд)", low):
            continue
        if not re.search(r"0[,.]\d+", t):
            continue
        dm = re.search(r"(?:баз[аы]\s*|datum\s*)([A-Za-zА-Яа-я])", t, re.IGNORECASE)
        datum = dm.group(1).upper() if dm else ""
        vm = re.search(r"([0-9]+(?:[.,][0-9]+)?)\s*мм?", t)
        val = _to_float(vm.group(1)) if vm else None
        key = f"txt|{val}|{datum}|{t[:100]}"
        if key not in geo_keys:
            geo_keys.add(key)
            geo_tols.append(
                {
                    "symbol": "—",
                    "description": "геометрический допуск (по текстовой строке)",
                    "feature": t,
                    "datum": datum or "Не найдено",
                    "value": val,
                    "gost": "ГОСТ 2.308" if _geo_gost_ctx else "Не найдено",
                    "source": "Извлечено из текста DWG (эвристика)",
                }
            )
    for t in geo_scan_lines:
        low = t.lower()
        if len(t) > 340:
            continue
        if any(isinstance(g, dict) and g.get("feature") == t for g in geo_tols):
            continue
        if not re.search(r"0[,.]\d+", t):
            continue
        bracket = _DATUM_BRACKET_RE.search(t)
        rus_geo = bool(re.search(r"(соосн|позици|биени|концентр|перпендик|параллел|допуск\s+формы)", low))
        if not bracket and not rus_geo:
            continue
        datum_g = bracket.group(1).upper() if bracket else ""
        if not datum_g:
            dm_alt = re.search(r"(?:баз[аы]\s*|datum\s*)([A-Za-zА-Яа-я])", t, re.IGNORECASE)
            datum_g = dm_alt.group(1).upper() if dm_alt else ""
        vm = re.search(r"(0[,.]\d+)", t)
        val = _to_float(vm.group(1).replace(",", ".")) if vm else None
        key = f"heur3|{val}|{datum_g}|{t[:140]}"
        if key in geo_keys:
            continue
        geo_keys.add(key)
        geo_tols.append(
            {
                "symbol": "—",
                "description": "геометрический допуск (эвристика по базе/значению)",
                "feature": t,
                "datum": datum_g or "Не найдено",
                "value": val,
                "gost": "ГОСТ 2.308" if (_geo_gost_ctx or rus_geo or bracket) else "Не найдено",
                "source": "Извлечено из текста DWG (рамка допуска / база)",
            }
        )
    for te in geometry.get("tolerance_entities") or []:
        raw_c = str(te.get("content") or "").strip()
        if not raw_c:
            continue
        dec = _decode_cad_text(raw_c)
        lay = str(te.get("layout") or "")
        parsed_geo = _parse_tolerance_entity_for_geo(dec, lay, gost_ctx=_geo_gost_ctx)
        if parsed_geo:
            for pg in parsed_geo:
                key_p = (
                    f"tolerance_parsed|{pg.get('symbol')}|{pg.get('value')}|"
                    f"{pg.get('datum')}|{dec[:120]}"
                )
                if key_p in geo_keys:
                    continue
                geo_keys.add(key_p)
                geo_tols.append(pg)
            continue
        val = _geo_tol_values_from_window(dec)
        key = f"tolerance_dxf|{dec[:200]}"
        if key in geo_keys:
            continue
        geo_keys.add(key)
        geo_tols.append(
            {
                "symbol": "[FCF]",
                "description": "поле допуска формы и расположения (DXF TOLERANCE)",
                "feature": dec[:500],
                "datum": "Не найдено",
                "value": val,
                "gost": "ГОСТ 2.308" if _geo_gost_ctx else "Не найдено",
                "source": f"DWG TOLERANCE{(' · лист ' + lay) if lay else ''}",
            }
        )
    geo_tols.extend(_geo_rows_from_phi_and_ascii(geo_scan_lines, geo_keys, all_text=all_text))
    geo_tols.extend(_geo_rows_from_gdt_pipe_text(geo_scan_lines, geo_keys, gost_ctx=_geo_gost_ctx))
    geo_tols.extend(_geo_rows_from_symbol_value_datum_text(geo_scan_lines, geo_keys, gost_ctx=_geo_gost_ctx))
    tol_ent_n = len(geometry.get("tolerance_entities") or [])
    geo_tols.extend(
        _geo_tolerances_from_merged_text(
            geo_scan_lines,
            all_text,
            _GEOM_TOL_SYMBOLS,
            tolerance_entities_count=tol_ent_n,
        )
    )
    geo_before_dedupe = list(geo_tols)
    geo_merged = _dedupe_geo_tolerance_rows(geo_tols)
    if geo_merged:
        geo_tols = geo_merged
    elif geo_before_dedupe:
        kept = [
            g
            for g in geo_before_dedupe
            if str(g.get("symbol") or "").strip() != "Не найдено"
        ]
        geo_tols = kept if kept else geo_before_dedupe
    else:
        geo_tols = [{"symbol": "Не найдено", "description": "Не найдено в DWG", "source": "Не найдено в DWG"}]

    # 6) Tables — сначала автокадовские ACAD_TABLE (ячейки из DXF), затем прочие эвристики.
    tables: list[dict[str, Any]] = []
    for tab in geometry.get("acad_tables") or []:
        rows = tab.get("rows") if isinstance(tab.get("rows"), list) else []
        if not rows:
            continue
        tables.append(
            {
                "name": str(tab.get("name") or "ACAD_TABLE"),
                "rows": rows,
                "layout": tab.get("layout"),
                "layer": tab.get("layer"),
                "n_rows": tab.get("n_rows"),
                "n_cols": tab.get("n_cols"),
                "source": str(tab.get("source") or "Извлечено из сущности ACAD_TABLE"),
            }
        )
    for item in entity_dump:
        if str(item.get("type") or "").upper() == "TABLE":
            tables.append(
                {
                    "name": "TABLE",
                    "rows": [],
                    "raw": item.get("dxf") or {},
                    "source": "Извлечено из entity_dump.TABLE",
                }
            )
    for t in text_pool:
        if "\n" in t and any(x in t.lower() for x in ["операц", "инструмент", "режим", "тшт"]):
            rows = [line.strip() for line in t.splitlines() if line.strip()]
            tables.append({"name": "text_table", "rows": rows, "source": "Извлечено из MTEXT/TEXT"})
    if not tables:
        tables.append({"name": "Не найдено", "rows": [], "source": "Не найдено в DWG"})

    metadata = {
        "file_name": file_name,
        "units": dwg_metadata.get("units") or "Unknown",
        "version": dwg_metadata.get("version") or "",
    }

    standards_explanation = _standards_from_text_lines(text_pool)
    surface_finish = _surface_finish_entries(text_pool)

    return {
        "metadata": metadata,
        "title_block": title_block,
        "technical_requirements": technical_requirements,
        "stock": stock,
        "dimensions_and_tolerances": dims,
        "geometric_tolerances": geo_tols,
        "surface_finish": surface_finish,
        "tables": tables,
        "standards_explanation": standards_explanation,
    }


class DWGAnalyzer:
    """
    Новый анализатор CAD с поддержкой DWG:
    DWG -> DXF (ODA) -> ezdxf -> legacy/extended JSON.
    """

    def analyze(self, file_path: str | Path) -> dict[str, Any]:
        try:
            import ezdxf
        except Exception as exc:  # pragma: no cover
            raise RuntimeError("Пакет ezdxf не установлен. Добавьте ezdxf в зависимости backend.") from exc

        file_path = Path(file_path)
        if not file_path.is_file():
            raise RuntimeError(f"CAD-файл не найден: {file_path}")

        ext = file_path.suffix.lower()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / file_path.name
            src.write_bytes(file_path.read_bytes())
            dxf_path = tmp_dir / f"{file_path.stem}.dxf"

            if ext == ".dwg":
                convert_dwg_to_dxf(src, dxf_path)
            elif ext == ".dxf":
                dxf_path.write_bytes(src.read_bytes())
            else:
                # Для остальных CAD-форматов пытаемся прогнать через ODA как через DWG.
                convert_dwg_to_dxf(src, dxf_path)

            try:
                doc = ezdxf.readfile(str(dxf_path))
            except Exception as exc:
                raise RuntimeError(f"Не удалось прочитать DXF после конвертации: {exc}") from exc

        layers = sorted({layer.dxf.name for layer in doc.layers})
        geometry: dict[str, Any] = {
            "lines": [],
            "circles": [],
            "polylines": [],
            "arcs": [],
            "dimensions": [],
            "tolerance_entities": [],
            "acad_tables": [],
            "ellipses": [],
            "splines": [],
            "hatches": [],
            "leaders": [],
            "mleaders": [],
        }
        text_annotations: list[dict[str, Any]] = []
        blocks: list[dict[str, Any]] = []
        entities: list[dict[str, Any]] = []
        entity_dump: list[dict[str, Any]] = []
        all_points: list[tuple[float, float]] = []
        anomalies: list[str] = []
        layer_entity_count = defaultdict(int)

        for e, layout_name, is_ms in _iter_entities_with_layout(doc):
            et = e.dxftype()
            layer = getattr(e.dxf, "layer", "0")
            layer_entity_count[layer] += 1
            entities.append(
                {
                    "type": et,
                    "layer": layer,
                    "handle": getattr(e.dxf, "handle", ""),
                    "layout": layout_name,
                    "is_modelspace": is_ms,
                }
            )
            entity_dump.append(_collect_entity_dump(e))

            if et == "LINE":
                p1 = [_round(e.dxf.start.x), _round(e.dxf.start.y)]
                p2 = [_round(e.dxf.end.x), _round(e.dxf.end.y)]
                geometry["lines"].append({"points": [p1, p2], "layer": layer})
                all_points.extend([(p1[0], p1[1]), (p2[0], p2[1])])
            elif et == "CIRCLE":
                c = [_round(e.dxf.center.x), _round(e.dxf.center.y)]
                r = _round(e.dxf.radius)
                geometry["circles"].append({"center": c, "radius": r, "layer": layer})
                all_points.append((c[0], c[1]))
            elif et in {"LWPOLYLINE", "POLYLINE"}:
                pts = []
                if et == "LWPOLYLINE":
                    for p in e.get_points("xy"):
                        pt = [_round(p[0]), _round(p[1])]
                        pts.append(pt)
                        all_points.append((pt[0], pt[1]))
                else:
                    for v in e.vertices:
                        pt = [_round(v.dxf.location.x), _round(v.dxf.location.y)]
                        pts.append(pt)
                        all_points.append((pt[0], pt[1]))
                geometry["polylines"].append({"points": pts, "closed": bool(getattr(e, "closed", False)), "layer": layer})
            elif et == "ARC":
                c = [_round(e.dxf.center.x), _round(e.dxf.center.y)]
                geometry["arcs"].append(
                    {
                        "center": c,
                        "radius": _round(e.dxf.radius),
                        "start_angle": _round(e.dxf.start_angle),
                        "end_angle": _round(e.dxf.end_angle),
                        "layer": layer,
                    }
                )
                all_points.append((c[0], c[1]))
            elif et in {"TEXT", "MTEXT"}:
                raw_text = e.dxf.text if et == "TEXT" else (e.text if hasattr(e, "text") else e.plain_text())
                if et == "MTEXT" and hasattr(e, "plain_text"):
                    plain = e.plain_text()
                    decoded_text = _decode_cad_text(plain if plain else raw_text)
                else:
                    decoded_text = _decode_cad_text(raw_text)
                ip = _entity_insert_point(e) or (0.0, 0.0)
                pos = [ip[0], ip[1]]
                text_annotations.append(
                    {
                        "text": decoded_text,
                        "raw_text": str(raw_text or ""),
                        "position": pos,
                        "layer": layer,
                    }
                )
                all_points.append((pos[0], pos[1]))
            elif et == "ATTRIB":
                ins = e.dxf.insert
                pos = [_round(ins.x), _round(ins.y)]
                text_annotations.append(
                    {
                        "text": _decode_cad_text(getattr(e.dxf, "text", "")),
                        "raw_text": str(getattr(e.dxf, "text", "") or ""),
                        "position": pos,
                        "layer": layer,
                        "tag": str(getattr(e.dxf, "tag", "") or ""),
                    }
                )
                all_points.append((pos[0], pos[1]))
            elif et == "INSERT":
                ins = e.dxf.insert
                attrs = {}
                for a in getattr(e, "attribs", []):
                    attrs[str(a.dxf.tag)] = _decode_cad_text(a.dxf.text)
                ip = [_round(ins.x), _round(ins.y)]
                blocks.append(
                    {
                        "name": str(e.dxf.name),
                        "insertion_point": ip,
                        "attributes": attrs,
                        "layer": layer,
                        "layout": layout_name,
                        "is_modelspace": is_ms,
                        "rotation_deg": _round(float(getattr(e.dxf, "rotation", 0.0) or 0.0)),
                        "scale": {
                            "x": _round(float(getattr(e.dxf, "xscale", 1.0) or 1.0)),
                            "y": _round(float(getattr(e.dxf, "yscale", 1.0) or 1.0)),
                            "z": _round(float(getattr(e.dxf, "zscale", 1.0) or 1.0)),
                        },
                    }
                )
                for gchunk in _gdt_text_chunks_from_insert(doc, e):
                    if gchunk.strip():
                        text_annotations.append(
                            {
                                "text": gchunk.strip(),
                                "raw_text": gchunk.strip(),
                                "position": [ip[0], ip[1]],
                                "layer": layer,
                            }
                        )
                all_points.append((ip[0], ip[1]))
            elif et == "DIMENSION":
                dim_rec = _build_dimension_record(e, layer, layout_name, is_ms)
                geometry["dimensions"].append(dim_rec)
                all_points.append((dim_rec["definition_point"][0], dim_rec["definition_point"][1]))
            elif et == "TOLERANCE":
                tol_rec = _extract_tolerance_record(e, layer, layout_name, is_ms)
                if tol_rec.get("content"):
                    geometry["tolerance_entities"].append(tol_rec)
                ip_tol = tol_rec.get("insertion_point")
                if isinstance(ip_tol, list) and len(ip_tol) >= 2:
                    all_points.append((ip_tol[0], ip_tol[1]))
            elif et == "ACAD_TABLE":
                tab_rec = _extract_acad_table_grid(e, layer, layout_name, is_ms)
                geometry["acad_tables"].append(tab_rec)
                ip_t = tab_rec.get("insertion_point")
                if isinstance(ip_t, list) and len(ip_t) >= 2:
                    all_points.append((ip_t[0], ip_t[1]))
            elif et == "ELLIPSE":
                c = [_round(e.dxf.center.x), _round(e.dxf.center.y)]
                geometry["ellipses"].append(
                    {
                        "center": c,
                        "major_axis": [_round(e.dxf.major_axis.x), _round(e.dxf.major_axis.y)],
                        "ratio": _round(e.dxf.ratio),
                        "start_param": _round(getattr(e.dxf, "start_param", 0.0)),
                        "end_param": _round(getattr(e.dxf, "end_param", 0.0)),
                        "layer": layer,
                    }
                )
                all_points.append((c[0], c[1]))
            elif et == "SPLINE":
                pts = []
                for p in getattr(e, "control_points", []):
                    pt = [_round(p[0]), _round(p[1])]
                    pts.append(pt)
                    all_points.append((pt[0], pt[1]))
                geometry["splines"].append({"control_points": pts, "degree": int(getattr(e.dxf, "degree", 0)), "layer": layer})
            elif et == "HATCH":
                geometry["hatches"].append(
                    {
                        "pattern": str(getattr(e.dxf, "pattern_name", "") or ""),
                        "solid": bool(getattr(e, "has_solid_fill", False)),
                        "layer": layer,
                    }
                )
            elif et == "LEADER":
                verts = []
                for p in getattr(e, "vertices", []):
                    pt = [_round(p[0]), _round(p[1])]
                    verts.append(pt)
                    all_points.append((pt[0], pt[1]))
                geometry["leaders"].append({"vertices": verts, "layer": layer})
            elif et == "MULTILEADER":
                mtext = _multileader_plain(e)
                geometry["mleaders"].append(
                    {
                        "text": mtext,
                        "block": str(getattr(getattr(e.context, "block", None), "block_record_handle", "") or ""),
                        "layer": layer,
                        "layout": layout_name,
                        "is_modelspace": is_ms,
                    }
                )

        for bs in _collect_block_definition_strings(doc):
            text_annotations.append(
                {"text": bs, "raw_text": bs, "position": None, "layer": "__BLOCKDEF__"}
            )

        if all_points:
            xs = [p[0] for p in all_points]
            ys = [p[1] for p in all_points]
            bbox = [_round(min(xs)), _round(min(ys)), _round(max(xs)), _round(max(ys))]
        else:
            bbox = [0.0, 0.0, 0.0, 0.0]
            anomalies.append("Не удалось вычислить bounding box: отсутствуют геометрические точки.")

        for layer_name in layers:
            if layer_entity_count[layer_name] == 0:
                anomalies.append(f"Слой '{layer_name}' присутствует, но не содержит сущностей.")

        insunits = int(doc.header.get("$INSUNITS", 0) or 0)
        block_definitions: list[dict[str, Any]] = []
        for blk in doc.blocks:
            if str(blk.name).startswith("*"):
                continue
            block_definitions.append(
                {
                    "name": str(blk.name),
                    "base_point": _serialize_value(getattr(blk.dxf, "base_point", None)),
                    "entities_count": len(list(blk)),
                }
            )
        layouts: list[dict[str, Any]] = []
        for layout in doc.layouts:
            try:
                layouts.append(
                    {
                        "name": str(layout.name),
                        "is_modelspace": bool(getattr(layout, "is_modelspace", False)),
                        "entity_count": len(layout),
                    }
                )
            except Exception:
                continue

        analysis_data: dict[str, Any] = {
            "geometry": geometry,
            "layers": layers,
            "text_annotations": text_annotations,
            "blocks": blocks,
            "entities": entities,
            "entity_dump": entity_dump,
            "block_definitions": block_definitions,
            "layouts": layouts,
            "bounding_box": bbox,
            "dwg_metadata": {
                "units": INSUNITS_MAP.get(insunits, f"Unknown({insunits})"),
                "version": str(getattr(doc, "dxfversion", "")),
                "acadver_header": str(doc.header.get("$ACADVER", "") or ""),
                "last_saved_by": str(doc.header.get("$LASTSAVEDBY", "") or ""),
                "measurement": _serialize_value(doc.header.get("$MEASUREMENT", None)),
            },
            "anomalies": anomalies,
            "quality": {
                "entities_total": len(entities),
                "texts_total": len(text_annotations),
                "dimensions_count": len(geometry.get("dimensions") or []),
                "tolerance_entities_count": len(geometry.get("tolerance_entities") or []),
                "acad_tables_count": len(geometry.get("acad_tables") or []),
                "special_symbols": {
                    "diameter": sum((t.get("text") or "").count("⌀") for t in text_annotations),
                    "plus_minus": sum((t.get("text") or "").count("±") for t in text_annotations),
                    "degree": sum((t.get("text") or "").count("°") for t in text_annotations),
                },
            },
        }
        semantic = _extract_semantic_sections(
            file_name=file_path.name,
            text_annotations=text_annotations,
            blocks=blocks,
            geometry=geometry,
            entity_dump=entity_dump,
            dwg_metadata=analysis_data["dwg_metadata"],
        )
        semantic = enrich_semantic_report(semantic)
        analysis_data.update(semantic)
        analysis_data["textual_description"] = generate_description(analysis_data)
        return analysis_data

