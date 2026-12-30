from pathlib import Path

import pytest

from backend.services.dwg_analyzer import DWGAnalyzer

try:
    import ezdxf  # noqa: F401

    HAS_EZDXF = True
except Exception:
    HAS_EZDXF = False

@pytest.mark.skipif(not HAS_EZDXF, reason="ezdxf not installed")
def test_dwg_analyzer_reads_dxf_and_returns_textual_description(tmp_path: Path) -> None:
    import ezdxf

    dxf_path = tmp_path / "sample.dxf"
    doc = ezdxf.new("R2018")
    msp = doc.modelspace()
    msp.add_line((0, 0), (100, 0), dxfattribs={"layer": "Стены"})
    msp.add_text("Вход", dxfattribs={"layer": "Текст"}).set_placement((10, 5))
    doc.saveas(dxf_path)

    result = DWGAnalyzer().analyze(dxf_path)
    assert "geometry" in result
    assert "layers" in result
    assert "textual_description" in result
    assert result["textual_description"]
    assert "title_block" in result
    assert "dimensions_and_tolerances" in result
    assert "tools_by_operation" in result
    assert "cutting_data" in result
    assert isinstance(result["bounding_box"], list)
    assert len(result["bounding_box"]) == 4


@pytest.mark.skipif(not HAS_EZDXF, reason="ezdxf not installed")
def test_dwg_analyzer_zone_logic_prefers_material_gost_over_general_tolerances(tmp_path: Path) -> None:
    import ezdxf

    dxf_path = tmp_path / "zone_case.dxf"
    doc = ezdxf.new("R2018")
    msp = doc.modelspace()
    msp.add_line((0, 0), (220, 0), dxfattribs={"layer": "Геометрия"})
    msp.add_text("БПАГ.313319.15.50.401 Корпус", dxfattribs={"layer": "Штамп"}).set_placement((185, 8))
    msp.add_text("ХВГ ГОСТ 5950-2000", dxfattribs={"layer": "Штамп"}).set_placement((185, 4))
    msp.add_text("Технические требования", dxfattribs={"layer": "ТТ"}).set_placement((150, 65))
    msp.add_text("1 HRC 55..59", dxfattribs={"layer": "ТТ"}).set_placement((150, 60))
    msp.add_text("4 Общие допуски по ГОСТ 30893.1", dxfattribs={"layer": "ТТ"}).set_placement((150, 55))
    doc.saveas(dxf_path)

    result = DWGAnalyzer().analyze(dxf_path)
    assert "5950" in str(result.get("title_block", {}).get("gost_material", ""))
    assert "30893" not in str(result.get("title_block", {}).get("gost_material", ""))
    assert "Технические требования" in str(result.get("technical_requirements", {}).get("note", ""))
    assert "55..59" not in str(result.get("title_block", {}).get("part_name", ""))
    assert str(result.get("stock", {}).get("gost", "")) in {"Не найдено", ""}


@pytest.mark.skipif(not HAS_EZDXF, reason="ezdxf not installed")
def test_dwg_analyzer_collects_dimension_strings_from_block_definitions(tmp_path: Path) -> None:
    import ezdxf

    dxf_path = tmp_path / "blk_dims.dxf"
    doc = ezdxf.new("R2018")
    blk = doc.blocks.new("TEST_DIM_BLOCK")
    blk.add_text("⌀170", dxfattribs={"height": 2.5}).set_placement((0, 0))
    blk.add_text("Ra 6.3", dxfattribs={"height": 2.5}).set_placement((0, 5))
    msp = doc.modelspace()
    msp.add_blockref("TEST_DIM_BLOCK", insert=(10, 10))
    doc.saveas(dxf_path)

    result = DWGAnalyzer().analyze(dxf_path)
    feats = [str(r.get("feature", "")) for r in result.get("dimensions_and_tolerances") or []]
    blob = " ".join(feats)
    assert "170" in blob
    surf = result.get("surface_finish") or []
    assert any("6.3" in str(s.get("note", "")) for s in surf)

