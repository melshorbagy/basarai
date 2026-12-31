from datetime import datetime, timezone

import pytest

from app.services.presets import (
    MODEL_FOR_PROVIDER,
    PLATFORM_PRESETS,
    PRESET_TO_ASPECT_RATIO,
    build_download_filename,
    sanitize_brand_name,
)


def test_presets_has_exactly_13_entries():
    assert len(PLATFORM_PRESETS) == 13


def test_presets_dimensions_within_db_bounds():
    for key, (w, h, _label) in PLATFORM_PRESETS.items():
        assert 256 <= w <= 4096, f"{key} width out of range"
        assert 256 <= h <= 4096, f"{key} height out of range"


def test_every_preset_has_an_aspect_ratio():
    assert set(PLATFORM_PRESETS.keys()) == set(PRESET_TO_ASPECT_RATIO.keys())


def test_aspect_ratios_are_from_supported_set():
    supported = {"1:1", "9:16", "16:9"}
    for ratio in PRESET_TO_ASPECT_RATIO.values():
        assert ratio in supported


def test_model_for_provider():
    assert MODEL_FOR_PROVIDER == {
        "openai": "gpt-image-2",
        "gemini": "gemini-3-pro-image-preview",
    }


def test_sanitize_brand_name_simple():
    assert sanitize_brand_name("My Brand!") == "my-brand"


def test_sanitize_brand_name_non_ascii_fallback():
    assert sanitize_brand_name("日本語") == "brand"


def test_sanitize_brand_name_only_punctuation_fallback():
    assert sanitize_brand_name("!!!---...") == "brand"


def test_sanitize_brand_name_truncation_at_40():
    raw = "A very long brand name with many many many words to test truncation"
    result = sanitize_brand_name(raw)
    assert len(result) <= 40
    assert not result.endswith("-")


def test_sanitize_brand_name_collapses_hyphens():
    assert sanitize_brand_name("foo  !! bar") == "foo-bar"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        pytest.param("بصر", "بصر", id="single-word"),
        pytest.param("قهوة الصباح", "قهوة-الصباح", id="spaces-become-hyphens"),
        pytest.param("أزياء، شتاء؟!", "أزياء-شتاء", id="arabic-punctuation"),
        pytest.param("Basar بصر", "basar-بصر", id="mixed-with-latin"),
        pytest.param("متجر ٢٠٢٦", "متجر-٢٠٢٦", id="arabic-digits"),
        pytest.param("بَصَرٌ", "بصر", id="diacritics-do-not-split-words"),
        pytest.param("بصـــر", "بصر", id="tatweel-removed"),
        pytest.param("ا\u0654زياء", "أزياء", id="decomposed-hamza"),
        pytest.param("پژواک گل", "پژواک-گل", id="extended-arabic-letters"),
        pytest.param("؟،؛", "brand", id="only-arabic-punctuation"),
    ],
)
def test_sanitize_brand_name_arabic(raw, expected):
    assert sanitize_brand_name(raw) == expected


def test_sanitize_brand_name_arabic_truncation_at_40():
    result = sanitize_brand_name("شركة التصميم " * 10)
    assert result.startswith("شركة-التصميم")
    assert len(result) <= 40
    assert not result.endswith("-")


@pytest.mark.parametrize("raw", ["../../بصر", "بصر/شعار", 'بصر\\:*?"<>|', "\u202eبصر\u200f"])
def test_sanitize_brand_name_arabic_stays_filename_safe(raw):
    result = sanitize_brand_name(raw)
    assert "بصر" in result
    assert not set(result) & set('/\\:*?"<>|.\u202e\u200f')


def test_build_download_filename_arabic_brand():
    dt = datetime(2026, 4, 11, 14, 30, 52, tzinfo=timezone.utc)
    result = build_download_filename("قهوة الصباح", "instagram_post", dt)
    assert result == "قهوة-الصباح-instagram_post-20260411-143052.png"


def test_build_download_filename_example_from_spec():
    dt = datetime(2026, 4, 11, 14, 30, 52, tzinfo=timezone.utc)
    result = build_download_filename("My Brand!", "instagram_post", dt)
    assert result == "my-brand-instagram_post-20260411-143052.png"


def test_build_download_filename_converts_to_utc():
    from datetime import timedelta, timezone as tz
    eastern = tz(timedelta(hours=-4))
    dt = datetime(2026, 4, 11, 10, 30, 52, tzinfo=eastern)
    result = build_download_filename("My Brand!", "instagram_post", dt)
    assert result == "my-brand-instagram_post-20260411-143052.png"
