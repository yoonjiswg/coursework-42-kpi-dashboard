from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def test_picker_loaded_on_all_pages():
    assert 'js/month-picker.js' in (ROOT/'templates/base.html').read_text(encoding='utf-8')
    for name in ('dashboard','detail','fields'):
        assert 'month' in (ROOT/f'templates/{name}.html').read_text(encoding='utf-8')

def test_picker_preserves_native_fallback_and_submission():
    js = (ROOT/'static/js/month-picker.js').read_text(encoding='utf-8')
    assert "native.type='hidden'" in js
    assert 'native.value=value' in js
    assert 'setCustomValidity' in js
