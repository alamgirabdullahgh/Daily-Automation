import html, re

AUTHOR = '<p style="text-align:center;color:#8a6d1f;font-weight:700;margin:0 0 14px;">লেখক: মুদাব্বির আব্দুল কাহ্হার</p>'
CARD = 'background:#fff;border:1px solid #e4d9b6;border-right:4px solid #c9a84c;border-radius:12px;padding:14px 16px;margin:10px 0;'
H = 'color:#1a4731;'
GREEN = 'color:#1a4731;font-weight:700;'


def fmt(t):
    """সাধারণ লেখা -> HTML। [[...]] = সবুজ গাঢ় অংশ, নতুন লাইন = <br>"""
    t = html.escape(t.strip('\n'), quote=False)
    t = re.sub(r'\[\[(.+?)\]\]', lambda m: '<span style="%s">%s</span>' % (GREEN, m.group(1)), t, flags=re.S)
    return t.replace('\n', '<br>')


def ar(text, ref=None, tr=None):
    s = '<div style="text-align:center;font-size:30px;line-height:2.1;color:#1a4731;margin:10px 0 4px;" dir="rtl">%s</div>' % html.escape(text, quote=False)
    line = ' '.join(x for x in [('"%s"' % tr) if tr else '', ('(%s)' % ref) if ref else ''] if x)
    if line:
        s += '<div style="text-align:center;color:#555;">%s</div>' % html.escape(line, quote=False)
    return s


def card(title, body='', *extras):
    """extras = ar(...) এর ফল (প্রস্তুত HTML)"""
    inner = '<b style="%s">%s</b>' % (H, html.escape(title, quote=False))
    if body.strip():
        inner += '<br>' + fmt(body)
    inner += ''.join(re.sub(r'\[\[(.+?)\]\]', lambda m: '<span style="%s">%s</span>' % (GREEN, m.group(1)), x, flags=re.S) for x in extras)
    return '<div style="%s">%s</div>' % (CARD, inner)


def section(title):
    return '<p style="text-align:center;background:#f4ecd0;color:#1a4731;border-radius:12px;padding:8px;margin:18px 0 6px;font-weight:700;">%s</p>' % html.escape(title, quote=False)


def foot(text):
    return '<p style="text-align:center;background:#1a4731;color:#fff;border-radius:12px;padding:10px;margin:14px 0 0;font-weight:700;">%s</p>' % html.escape(text, quote=False)


def post(title, *parts):
    body = '<div style="line-height:1.9;color:#1a2e22;">\n' + AUTHOR + '\n' + '\n'.join(parts) + '\n</div>\n'
    return {'title': title, 'content': body}
