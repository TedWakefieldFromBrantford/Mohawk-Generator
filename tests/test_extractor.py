import pytest

from mohawk.extractor.tables import (
    clean_cell,
    detect_shape,
    is_filled,
    is_template_blank,
    parse_markdown_tables,
    split_pages,
)


SAMPLE_SHAPE_1 = """
## Page 159

### **-aton** — **A stem** — **ká:tons**

| Person | COMMAND | HABITUAL | PERFECTIVE |
| --- | --- | --- | --- |
| I | | **ká:tons** | **wakatón:hon** |
| you | **sá:ton** | **sá:tons** | **satón:hon** |
"""


SAMPLE_SHAPE_4B = """
## Page 216

| STATIVE | FUTURE STATIVE |
| --- | --- |
| I | te___ahsénthos | ten___ahsenthósheke |
| you | te___ahsénthos | ten___ahsenthósheke |
"""


def test_split_pages():
    pages = split_pages(SAMPLE_SHAPE_1)
    assert len(pages) == 1
    assert pages[0][0] == 159
    assert "-aton" in pages[0][1]


def test_parse_markdown_tables():
    pages = split_pages(SAMPLE_SHAPE_1)
    tables = parse_markdown_tables(pages[0][1])
    assert len(tables) == 1
    assert len(tables[0]) == 3  # header + 2 data rows
    assert tables[0][0][0] == "Person"


def test_detect_shape_1():
    pages = split_pages(SAMPLE_SHAPE_1)
    assert detect_shape(pages[0][1]) == "1"


def test_detect_shape_4b():
    pages = split_pages(SAMPLE_SHAPE_4B)
    assert detect_shape(pages[0][1]) == "4b"


def test_clean_cell_strips_bold():
    assert clean_cell("**ká:tons**") == "ká:tons"
    assert clean_cell("  *x*  ") == "x"


def test_is_template_blank():
    assert is_template_blank("te___ahsénthos")
    assert not is_template_blank("tewakhwihshenheyónhake")


def test_is_filled():
    assert is_filled("**ká:tons**")
    assert not is_filled("")
    assert not is_filled("   ")
    assert not is_filled("te___ahsénthos")
