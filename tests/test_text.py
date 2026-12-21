from jprag.pdf import remove_repeated_lines
from jprag.text import join_broken_lines, normalize, split_sentences


def test_normalize_fullwidth_and_halfwidth_katakana():
    assert normalize("ＡＩ　２０２４年 ｶﾀｶﾅ") == "AI 2024年 カタカナ"


def test_join_broken_lines_japanese_no_space():
    text = "我が国のインターネット\n利用率は上昇した。\n次の文。"
    assert join_broken_lines(text) == "我が国のインターネット利用率は上昇した。\n次の文。"


def test_join_broken_lines_latin_gets_space():
    assert join_broken_lines("Society\n5.0の実現") == "Society 5.0の実現"


def test_blank_line_is_paragraph_break():
    assert join_broken_lines("見出し\n\n本文") == "見出し\n本文"


def test_split_sentences_keeps_closing_bracket():
    text = "彼は「重要です。」と述べた。次に進む!本当?"
    assert split_sentences(text) == ["彼は「重要です。」", "と述べた。", "次に進む!", "本当?"]


def test_remove_repeated_headers_and_page_numbers():
    kana = "あいうえおか"
    pages = [
        [
            f"第{i}章 デジタル化の動向",
            f"冒頭{kana[i - 1]}",
            "本文12.3%",
            f"結び{kana[i - 1]}",
            f"- {i} -",
        ]
        for i in range(1, 7)
    ]
    cleaned = remove_repeated_lines(pages)
    # Header and footer go; a mid-page line repeated on every page stays
    assert cleaned == [[f"冒頭{k}", "本文12.3%", f"結び{k}"] for k in kana]
