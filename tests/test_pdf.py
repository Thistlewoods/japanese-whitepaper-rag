"""Layout-noise filters, from problems seen in real 情報通信白書 PDFs."""

import pymupdf

from jprag.pdf import (
    TextLine,
    body_font_size,
    extract_pages,
    filter_layout_noise,
    lines_from_page_dict,
)

BODY = "本文の行です。生成AIの利用は企業規模によって差があり、大企業ほど導入が進んでいる。"


def line(text, size=10.3, bbox=(60, 100, 500, 115), horizontal=True):
    return TextLine(text=text, size=size, bbox=bbox, horizontal=horizontal)


def test_vertical_side_tab_is_dropped():
    lines = [line(BODY), line("企", 8.5, (14, 269, 23, 277), horizontal=False)]
    assert [ln.text for ln in filter_layout_noise(lines, 10.3)] == [BODY]


def test_small_chart_text_dropped_but_caption_kept():
    lines = [
        line("図表Ⅰ-1-1-2", 8.5),
        line("日本における生成AIサービスの利用経験", 8.5),
        line("55.0", 6.4),
        line("100(%)", 6.4),
        line("テキスト生成AIサービス", 6.4),
        line("＊1 20歳以上で利用経験があると回答した割合は52.2%であった。", 7.1),
        line(BODY),
    ]
    kept = [ln.text for ln in filter_layout_noise(lines, 10.3)]
    # Footnotes (7.1pt) hold real facts and must survive; chart internals (6.4pt) must not
    assert kept == [
        "図表Ⅰ-1-1-2",
        "日本における生成AIサービスの利用経験",
        "＊1 20歳以上で利用経験があると回答した割合は52.2%であった。",
        BODY,
    ]


def test_double_drawn_heading_kept_once():
    heading = line("個人におけるAI利用", 24.8, (195, 26, 441, 66))
    same_place = line("個人におけるAI利用", 24.8, (195.2, 26.1, 441.0, 65.8))
    elsewhere = line("個人におけるAI利用", 24.8, (195, 400, 441, 440))
    kept = filter_layout_noise([heading, same_place, elsewhere], 10.3)
    assert len(kept) == 2  # mid-page repeat kept


def test_body_size_ignores_many_short_chart_labels():
    # Chart pages hold more small characters overall than body text does
    chart = [line(f"{i}.{i}", 6.4) for i in range(200)]
    body = [line(BODY) for _ in range(5)]
    assert body_font_size([chart + body]) == 10.3


def test_no_body_size_keeps_everything_horizontal():
    lines = [line("小さい", 5.0), line("縦", horizontal=False)]
    assert [ln.text for ln in filter_layout_noise(lines, None)] == ["小さい"]


def test_lines_from_page_dict():
    page = {
        "blocks": [
            {"type": 1},  # image block: no lines
            {
                "lines": [
                    {
                        "dir": (1.0, 0.0),
                        "bbox": (0, 0, 10, 10),
                        "spans": [{"text": "第1 節", "size": 14.0}, {"text": "1", "size": 26.2}],
                    },
                    {
                        "dir": (0.0, 1.0),
                        "bbox": (0, 0, 9, 9),
                        "spans": [{"text": "企", "size": 8.5}],
                    },
                    {"dir": (1.0, 0.0), "bbox": (0, 0, 1, 1), "spans": [{"text": " ", "size": 9}]},
                ]
            },
        ]
    }
    lines = lines_from_page_dict(page)
    assert [(ln.text, ln.size, ln.horizontal) for ln in lines] == [
        ("第1 節1", 26.2, True),
        ("企", 8.5, False),
    ]


def test_extract_pages_end_to_end(tmp_path):
    """A real PDF with body text, small chart labels and a vertical margin tab."""
    path = tmp_path / "sample.pdf"
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    for i in range(6):
        page.insert_text((60, 120 + 16 * i), BODY, fontname="japan", fontsize=10.3)
    page.insert_text((300, 400), "55.0", fontname="japan", fontsize=6.4)
    page.insert_text((20, 300), "第2章", fontname="japan", fontsize=8.5, rotate=90)
    doc.save(path)
    doc.close()

    text = extract_pages(path)[0].text
    assert "生成AIの利用" in text
    assert "55.0" not in text
    assert "章" not in text
