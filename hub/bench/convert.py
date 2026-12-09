import html, re, sys
page, n, title_out = sys.argv[1], sys.argv[2], sys.argv[3]
src = open(page, encoding="utf-8").read()
arts = re.findall(r'<article class="day-desc">(.*?)</article>', src, re.S)
art = arts[int(sys.argv[4]) if len(sys.argv) > 4 else 0]
m = re.search(r'<h2[^>]*>--- (?:Day \d+: )?(.*?) ---</h2>', art)
title = m.group(1) if m else ""
art = re.sub(r'<h2[^>]*>.*?</h2>', '', art, flags=re.S)
def pre(m):
    body = m.group(1)
    body = re.sub(r'</?em>', '', body)
    body = re.sub(r'</?code>', '', body)
    body = html.unescape(re.sub(r'<[^>]+>', '', body)).rstrip('\n')
    return '\n\n```text\n' + body + '\n```\n\n'
art = re.sub(r'<pre>(.*?)</pre>', pre, art, flags=re.S)
art = re.sub(r'<li>(.*?)</li>', lambda m: '\n- ' + m.group(1).strip() + '\n', art, flags=re.S)
art = re.sub(r'</?[uo]l>', '\n\n', art)
art = re.sub(r'<code><em>(.*?)</em></code>', r'**`\1`**', art, flags=re.S)
art = re.sub(r'<em>(.*?)</em>', r'**\1**', art, flags=re.S)
art = re.sub(r'<code>(.*?)</code>', r'`\1`', art, flags=re.S)
art = re.sub(r'<a [^>]*href="([^"]*)"[^>]*>(.*?)</a>', r'[\2](\1)', art, flags=re.S)
art = re.sub(r'<p>(.*?)</p>', lambda m: '\n\n' + m.group(1).strip() + '\n\n', art, flags=re.S)
art = re.sub(r'<span[^>]*>(.*?)</span>', r'\1', art, flags=re.S)
art = re.sub(r'<[^>]+>', '', art)
art = html.unescape(art)
art = re.sub(r'\n{3,}', '\n\n', art).strip() + '\n'
print(title)
open(title_out, 'w').write(art)
