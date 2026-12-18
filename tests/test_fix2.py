from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def test_shared_template_disables_phone_detection():
    html = (ROOT / 'templates/base.html').read_text(encoding='utf-8')
    assert '<meta name="format-detection" content="telephone=no">' in html

def test_month_control_layout_rules():
    css = (ROOT / 'static/css/style.css').read_text(encoding='utf-8')
    assert '.period-form>div{min-width:0;overflow:hidden' not in css
    assert '.fields>div,.period-form>div{min-width:0;max-width:100%;overflow:visible}' in css
    assert 'input[type=month],.period-form input[type=month]{-webkit-appearance:none;appearance:none;' in css
    assert '::-webkit-date-and-time-value' in css
