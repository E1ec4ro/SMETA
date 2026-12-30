"""Разбор строк размеров из DWG (без файла)."""

import re

from backend.services.dwg_analyzer import _detach_tt_radius_suffix, _rows_from_dimension_strings


def test_rows_from_dimension_strings_parses_diameter_fit_tolerance() -> None:
    texts = [
        "⌀105 H8 (+0.054)",
        "Ø114,6 (+0,01/-0,04)",
        "120 (-0.015/-0.035)",
        "Ø4 H7 (+0.012)",
        "6 отв M6-7H",
        "58,9 (+0.05)",
    ]
    rows = _rows_from_dimension_strings(texts)
    assert len(rows) >= 5
    noms = {r.get("nominal") for r in rows if r.get("nominal") is not None}
    assert 105.0 in noms or 105 in noms
    threads = [r for r in rows if r.get("thread")]
    assert threads


def test_rows_skip_general_tolerance_note() -> None:
    rows = _rows_from_dimension_strings(["Общие допуски по ГОСТ 30893.1 H12"])
    assert rows == []


def test_unicode_minus_sign_parsed_as_tolerance() -> None:
    from backend.services.dwg_analyzer import _parse_paren_deviations

    lo, hi = _parse_paren_deviations("58,9\u22120,05")
    assert hi is None and lo is not None and abs(float(lo) + 0.05) < 1e-9


def test_linear_minus_negative_fraction_nominal() -> None:
    rows = _rows_from_dimension_strings(["111,6 -0,1"])
    assert rows and rows[0].get("nominal") == 111.6
    assert rows[0].get("deviation_lower") is not None


def test_diameter_bilateral_negative_pair() -> None:
    rows = _rows_from_dimension_strings(["⌀120 -0,015/-0,035"])
    assert rows and rows[0].get("nominal") == 120.0
    assert rows[0].get("deviation_lower") is not None and rows[0].get("deviation_upper") is not None


def test_sanitize_drops_bare_14_and_lonely_six() -> None:
    from backend.services.dwg_analyzer import _sanitize_dimension_rows

    rows = [
        {"feature": "14", "nominal": 14.0, "tolerance": "Не найдено"},
        {"feature": "6 отв M6-7H", "nominal": None, "thread": "M6-7H"},
        {"feature": "6", "nominal": 6.0, "tolerance": "Не найдено"},
    ]
    out = _sanitize_dimension_rows(rows)
    assert len(out) == 1
    assert out[0].get("thread")


def test_trailing_space_plus_deviation_parsed() -> None:
    rows = _rows_from_dimension_strings(["58,9 +0,05"])
    assert rows and rows[0].get("nominal") == 58.9
    assert rows[0].get("deviation_upper") is not None


def test_radius_R_suffix_not_iso_fit() -> None:
    rows = _rows_from_dimension_strings(["114,6 R2"])
    assert rows and rows[0].get("fit") in (None, "")
    assert rows[0].get("nominal") == 114.6


def test_merge_skips_bracket_with_lonely_H7() -> None:
    from backend.services.dwg_analyzer import _merge_dimension_fragments

    pool = _merge_dimension_fragments(["[⌀114,6 (+0,01/-0,04)]", "H7 (+0.012)"])
    assert not any("[" in x and re.search(r"\bH7\b", x) for x in pool)


def test_merge_skips_bracket_with_standalone_R2() -> None:
    from backend.services.dwg_analyzer import _merge_dimension_fragments

    pool = _merge_dimension_fragments(["[⌀114,6 (+0,01/-0,04)]", "R2"])
    assert not any("[" in x and "R2" in x for x in pool)


def test_metric_thread_M6_not_interpreted_as_iso_fit_IT() -> None:
    rows = _rows_from_dimension_strings(["6 M6", "6 отв M6-7H", "6 отв. М6-7Н"])
    assert any(r.get("thread") for r in rows)
    assert not any((r.get("fit") or "").upper().startswith("M") for r in rows)


def test_detach_radius_suffix_from_tt_blob() -> None:
    blob = (
        "1 HRC 55..59; 9 Кромки 1, 2, 3 не притуплять; R0,2 max; R0,4"
    )
    body, tail = _detach_tt_radius_suffix(blob)
    assert "не притуплять" in body
    assert "R0,4" in tail
    assert "R0,2" in tail


def test_surface_finish_dedupes_ra032_vs_ra032_typo() -> None:
    from backend.services.dwg_analyzer import _surface_finish_entries

    rows = _surface_finish_entries(["Ra 0,032", "Ra 0,32", "Ra 6,3"])
    lines = [str(r.get("note") or "") for r in rows]
    assert any(re.search(r"Ra\s*0[,.]032", ln, re.I) for ln in lines)
    # Отброшен «Ra 0,32» без лишней «3» в записи
    assert not any(
        re.search(r"Ra\s*0[,.]32\b", ln, re.I) and "032" not in ln.replace(" ", "") for ln in lines
    )


def test_linear_with_metric_tail_drops_false_fit() -> None:
    rows = _rows_from_dimension_strings(["12 M8"])
    assert rows
    assert rows[0].get("fit") in (None, "")


def test_geo_tol_window_prefers_small_tolerance_over_nominal() -> None:
    from backend.services.dwg_analyzer import _geo_tol_values_from_window

    v = _geo_tol_values_from_window("размер 114,6 ◎ 0,01 отн. базы В")
    assert v is not None
    assert abs(float(v) - 0.01) < 1e-9


def test_geo_merged_text_without_symbols_returns_empty() -> None:
    """Без символов ДФР и без ссылок на ГОСТ объединённый проход не даёт ложных срабатываний."""
    from backend.services.dwg_analyzer import _GEOM_TOL_SYMBOLS, _geo_tolerances_from_merged_text

    assert _geo_tolerances_from_merged_text(["линейный размер 100 мм без допусков"], "", _GEOM_TOL_SYMBOLS) == []


def test_geo_merged_text_runs_on_symbol_even_without_gost_line() -> None:
    """Символ ◎ в объединённом тексте достаточен для извлечения (чертёж без строки «ГОСТ 2.308»)."""
    from backend.services.dwg_analyzer import _GEOM_TOL_SYMBOLS, _geo_tolerances_from_merged_text

    rows = _geo_tolerances_from_merged_text(["◎ 0,01 база В"], "", _GEOM_TOL_SYMBOLS)
    assert rows and any(r.get("symbol") == "◎" for r in rows)


def test_effective_dimension_display_substitutes_measurement() -> None:
    from backend.services.dwg_analyzer import _effective_dimension_display

    assert _effective_dimension_display("", 105.4, "linear_rotated") == "105,4"
    assert _effective_dimension_display("<>", 50.0, "diameter").startswith("⌀")
    assert _effective_dimension_display("<>", 12.5, "radius").startswith("R")


def test_dimension_subtype_known_codes() -> None:
    from backend.services.dwg_analyzer import _dimension_subtype

    assert _dimension_subtype(3) == "diameter"
    assert _dimension_subtype(4) == "radius"
    assert _dimension_subtype(None) == "unknown"


def test_bracketed_diameter_joint_flag_and_deviations() -> None:
    rows = _rows_from_dimension_strings(["[⌀114,6 (+0,01/-0,04)]"])
    assert rows and rows[0].get("joint_bracket")
    assert rows[0].get("nominal") == 114.6
    assert rows[0].get("deviation_upper") is not None


def test_bracket_n_glyph_normalized_like_diameter() -> None:
    """Частый артефакт экспорта: «n» вместо знака диаметра внутри [ ]."""
    rows = _rows_from_dimension_strings(["[n114,6 (+0,01/-0,04)]"])
    assert rows and rows[0].get("joint_bracket")
    assert rows[0].get("nominal") == 114.6


def test_merge_linear_with_caret_superscript_deviation() -> None:
    from backend.services.dwg_analyzer import (
        _filter_ambiguous_dimension_rows,
        _merge_dimension_fragments,
        _rows_from_dimension_strings,
    )

    pool = _merge_dimension_fragments(["58,9", "^+0,05"])
    rows = _filter_ambiguous_dimension_rows(_rows_from_dimension_strings(pool))
    r58 = [r for r in rows if r.get("nominal") == 58.9]
    assert r58
    assert r58[0].get("deviation_upper") is not None


def test_drop_spurious_N_max_row() -> None:
    from backend.services.dwg_analyzer import _drop_spurious_dimension_rows

    rows = [
        {"feature": "1 max", "nominal": 1.0, "tolerance": "Не найдено"},
        {"feature": "10", "nominal": 10.0, "tolerance": "Не найдено"},
    ]
    out = _drop_spurious_dimension_rows(rows)
    assert len(out) == 1
    assert out[0].get("nominal") == 10


def test_geo_ascii_perp_and_phi_zone() -> None:
    from backend.services.dwg_analyzer import _geo_rows_from_phi_and_ascii

    keys: set[str] = set()
    ctx = "Общие допуски ГОСТ 30893.2-Н"
    rows_kw = _geo_rows_from_phi_and_ascii(["PERP 0,01 B"], keys, all_text=ctx)
    rows_phi = _geo_rows_from_phi_and_ascii(["φ 0,1 [B]"], keys, all_text=ctx)
    assert any(r.get("symbol") == "⊥" for r in rows_kw)
    assert any(r.get("value") == 0.1 for r in rows_phi)


def test_merge_skips_small_integer_bracket_glue() -> None:
    from backend.services.dwg_analyzer import _merge_dimension_fragments, _rows_from_dimension_strings

    pool = _merge_dimension_fragments(["20", "[n114,6 (+0,01/-0,04)]"])
    rows = _rows_from_dimension_strings(pool)
    n114 = [r for r in rows if r.get("nominal") == 114.6]
    assert n114, "ожидался разбор скобочного диаметра 114,6"
    assert not any(r.get("nominal") == 20.0 and "[" in str(r.get("feature") or "") for r in rows)


def test_superscript_upper_deviation() -> None:
    rows = _rows_from_dimension_strings(["58,9^{+0,05}"])
    assert rows and rows[0].get("nominal") == 58.9
    assert rows[0].get("deviation_upper") is not None


def test_merge_dimension_fragments_diameter_and_fit() -> None:
    from backend.services.dwg_analyzer import (
        _filter_ambiguous_dimension_rows,
        _merge_dimension_fragments,
        _rows_from_dimension_strings,
    )

    pool = _merge_dimension_fragments(["⌀105", "H8 (+0.054)"])
    rows = _filter_ambiguous_dimension_rows(_rows_from_dimension_strings(pool))
    nom105 = [r for r in rows if r.get("nominal") == 105.0 or r.get("nominal") == 105]
    assert nom105
    assert nom105[0].get("fit") or nom105[0].get("deviation_upper") is not None


def test_filter_drops_weak_duplicate_nominal() -> None:
    from backend.services.dwg_analyzer import _filter_ambiguous_dimension_rows

    rows = [
        {
            "feature": "⌀105 H8 (+0.054)",
            "nominal": 105.0,
            "fit": "H8",
            "deviation_upper": 0.054,
            "deviation_lower": None,
        },
        {"feature": "105", "nominal": 105.0, "tolerance": "Не найдено"},
    ]
    out = _filter_ambiguous_dimension_rows(rows)
    assert len(out) == 1


def test_geo_merged_text_finds_coax_symbol() -> None:
    from backend.services.dwg_analyzer import _GEOM_TOL_SYMBOLS, _geo_tolerances_from_merged_text

    rows = _geo_tolerances_from_merged_text(
        ["◎", "0,01 отн. базы В"],
        "ГОСТ 2.308-2011",
        _GEOM_TOL_SYMBOLS,
    )
    assert any(r.get("symbol") == "◎" for r in rows)


def test_parse_tolerance_entity_extracts_coax_and_datum() -> None:
    from backend.services.dwg_analyzer import _parse_tolerance_entity_for_geo

    rows = _parse_tolerance_entity_for_geo("◎ 0,02 отн. базы В", "", gost_ctx=True)
    assert rows
    assert rows[0].get("symbol") == "◎"
    assert rows[0].get("datum") == "В"


def test_filter_ambiguous_prefers_diameter_row_among_conflicting_fits() -> None:
    from backend.services.dwg_analyzer import _filter_ambiguous_dimension_rows

    rows = [
        {
            "feature": "114,6 H8",
            "nominal": 114.6,
            "fit": "H8",
            "it": 8,
            "deviation_upper": 0.054,
        },
        {
            "feature": "⌀114,6 H7 (+0,025)",
            "nominal": 114.6,
            "fit": "H7",
            "it": 7,
            "deviation_upper": 0.025,
        },
    ]
    out = _filter_ambiguous_dimension_rows(rows)
    assert len(out) == 1
    assert out[0].get("fit") == "H7"
    assert "⌀" in str(out[0].get("feature") or "")


def test_reference_paren_flag_on_dimension_row() -> None:
    rows = _rows_from_dimension_strings(["(⌀126)"])
    assert rows and rows[0].get("reference_dimension")


def test_sanitize_strips_glued_groove_from_edge_nominal() -> None:
    from backend.services.dwg_analyzer import _sanitize_dimension_rows

    rows = [
        {
            "feature": "14 5,5+0,05^-0",
            "nominal": 14.0,
            "tolerance": "числовой допуск",
            "deviation_lower": 0.0,
            "deviation_upper": None,
            "fit": None,
            "it": None,
            "source": "test",
        }
    ]
    out = _sanitize_dimension_rows(rows)
    assert len(out) == 1
    assert out[0].get("feature") == "14"
    assert out[0].get("deviation_lower") is None


def test_merge_blocks_hole_leader_with_numeric_fragments() -> None:
    from backend.services.dwg_analyzer import _merge_dimension_fragments

    pool = _merge_dimension_fragments(["6 отв. М6-7Н", "14", "n111,6", "[⌀114,6 (+0,01/-0,04)]"])
    assert not any(re.search(r"^\d{1,3}\s+6\s*отв", s) for s in pool)
    assert not any(re.search(r"n111[,.]6.+6\s*отв", s, re.IGNORECASE) for s in pool)


def test_bracket_diameter_with_thread_suffix_gives_numeric_tolerance_not_fit() -> None:
    rows = _rows_from_dimension_strings(
        ["[⌀114,6 (+0,01/-0,04)]", "⌀4 H7 (+0,012)", "6 отв. М6-7Н"]
    )
    r114 = [r for r in rows if r.get("nominal") == 114.6]
    assert r114
    assert r114[0].get("fit") in (None, "")
    assert r114[0].get("deviation_upper") is not None


def test_combined_bracket_line_emits_diameter_and_thread() -> None:
    rows = _rows_from_dimension_strings(["[⌀114,6 (+0,01/-0,04)] 6 отв. М6-7Н"])
    assert any(r.get("nominal") == 114.6 for r in rows)
    assert any(r.get("thread") for r in rows)


def test_geo_gdt_pipe_pattern_row() -> None:
    from backend.services.dwg_analyzer import _geo_rows_from_gdt_pipe_text

    keys: set[str] = set()
    rows = _geo_rows_from_gdt_pipe_text(
        ["⊕ ⌀0,1 | B общие ГОСТ 30893.2"],
        keys,
        gost_ctx=True,
    )
    assert rows and rows[0].get("datum") == "B"
    assert abs(float(rows[0]["value"]) - 0.1) < 1e-9


def test_parse_hat_pair_inline_after_diameter() -> None:
    from backend.services.dwg_analyzer import _parse_paren_deviations

    lo, hi = _parse_paren_deviations("[⌀114,6+0,01^-0,04]")
    assert lo is not None and hi is not None
    assert abs(lo + 0.04) < 1e-9 and abs(hi - 0.01) < 1e-9


def test_parse_paren_pair_orders_minus_before_plus() -> None:
    from backend.services.dwg_analyzer import _parse_paren_deviations

    lo, hi = _parse_paren_deviations("⌀114,6 (-0,04/+0,01)")
    assert lo is not None and hi is not None
    assert abs(lo + 0.04) < 1e-9 and abs(hi - 0.01) < 1e-9
    lo2, hi2 = _parse_paren_deviations("⌀114,6 (+0,01/-0,04)")
    assert abs(lo2 + 0.04) < 1e-9 and abs(hi2 - 0.01) < 1e-9


def test_linear_row_deviations_scoped_after_nominal() -> None:
    rows = _rows_from_dimension_strings(["4 H7 (+0,012) хвост 5,5+0,05"])
    r4 = [r for r in rows if r.get("nominal") == 4.0]
    assert r4
    assert r4[0].get("deviation_upper") is not None
    assert abs(float(r4[0]["deviation_upper"]) - 0.012) < 1e-9


def test_geo_symbol_value_datum_without_pipe() -> None:
    from backend.services.dwg_analyzer import _geo_rows_from_symbol_value_datum_text

    keys: set[str] = set()
    rows = _geo_rows_from_symbol_value_datum_text(
        ["◎ 0,01 В лист чертежа ГОСТ 30893.2"],
        keys,
        gost_ctx=True,
    )
    assert rows and rows[0].get("symbol") == "◎"
    assert rows[0].get("datum") == "В"
