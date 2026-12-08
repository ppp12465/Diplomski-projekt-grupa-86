from pathlib import Path
from html import escape
import shutil
import nbformat
from nbconvert.filters.markdown_mistune import IPythonRenderer, MarkdownWithMath

MEMBERS = [
    ('marija', 'Marija Dundović'),
    ('ante', 'Ante Juričić'),
    ('patrik', 'Patrik Pašić'),
    ('nena', 'Nena Tolić'),
]
TITLE = 'Metoda najmanjih kvadrata – teorijska osnova, numerički aspekti i primjene u različitim područjima'
HEAD = r'''<!doctype html>
<html lang="hr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Diplomski projekt – Grupa 86</title>
<link rel="stylesheet" href="https://pyscript.net/releases/2026.6.2/core.css">
<script type="module" src="https://pyscript.net/releases/2026.6.2/core.js"></script>
<script>
window.MathJax = {tex: {inlineMath: [['$', '$'], ['\\(', '\\)']],
 displayMath: [['$$', '$$'], ['\\[', '\\]']]},
 options: {skipHtmlTags: ['script','noscript','style','textarea','pre','code']}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>
<style>
*{box-sizing:border-box} body{margin:0;background:#f4f6f9;color:#1c2938;font:16px/1.65 system-ui,sans-serif}
header{background:#172338;color:white;padding:42px max(24px,calc((100vw - 1060px)/2))} header h1{line-height:1.25;font-size:clamp(25px,4vw,36px)}
main{max-width:1100px;margin:auto;padding:24px} section{background:white;border:1px solid #e1e6ee;border-radius:12px;padding:clamp(16px,4vw,36px);margin-bottom:28px;overflow-wrap:anywhere} section>h2{border-bottom:2px solid #dce5ef;padding-bottom:12px}
.cell{margin:20px 0}.cell textarea{width:100%;min-height:84px;resize:vertical;font:14px/1.5 ui-monospace,Consolas,monospace;background:#f6f8fa;color:#172338;border:1px solid #cbd5e1;border-radius:6px;padding:12px;tab-size:4;white-space:pre;overflow:auto}
button{border:0;border-radius:6px;background:#1d4ed8;color:white;font:inherit;padding:6px 15px;cursor:pointer} button:disabled{background:#64748b;cursor:wait}.output{margin-top:8px;overflow:auto}.output:empty{display:none} pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f8fafc;padding:10px} img{max-width:100%;height:auto} table{border-collapse:collapse;display:block;overflow:auto} td,th{border:1px solid #ddd;padding:5px 10px} #status{font-size:14px;background:#e8eef8;padding:12px;border-radius:6px} .saved{font-size:12px;color:#586578}
</style></head><body>'''

def saved_output(cell):
    result = []
    for out in cell.get('outputs', []):
        kind = out.get('output_type')
        data = out.get('data', {})
        if 'image/png' in data or 'image/jpeg' in data:
            mime = 'image/png' if 'image/png' in data else 'image/jpeg'
            result.append(f'<img alt="Spremljeni graf" src="data:{mime};base64,{escape(data[mime], quote=True)}">')
        elif kind == 'stream':
            result.append('<pre>'+escape(out.get('text',''))+'</pre>')
        elif kind == 'error':
            result.append('<pre>'+escape(out.get('ename','')+': '+out.get('evalue',''))+'</pre>')
        elif 'text/plain' in data:
            result.append('<pre>'+escape(data['text/plain'])+'</pre>')
    return ('<div class="saved">Spremljeni rezultat</div>'+''.join(result)) if result else ''

def build():
    parts = [HEAD, '<header><p>FER · Diplomski projekt · Grupa 86</p><h1>'+escape(TITLE)+'</h1></header><main>', '<p id="status" role="status">Učitavanje Python okruženja… Tekst i spremljeni rezultati dostupni su odmah.</p>']
    for key, name in MEMBERS:
        notebook = nbformat.read(key+'.ipynb', as_version=4)
        parts.append(f'<section id="{key}"><h2>{escape(name)}</h2>')
        for i, cell in enumerate(notebook.cells):
            if cell.cell_type == 'markdown':
                renderer = IPythonRenderer(escape=False, attachments=cell.get('attachments', {}))
                parts.append(MarkdownWithMath(renderer=renderer).render(cell.source))
            elif cell.cell_type == 'code':
                ident = f'{key}-{i}'
                rows = max(3, min(24, cell.source.count('\n')+2))
                parts.append(f'<div class="cell"><textarea id="code-{ident}" aria-label="Python kod {ident}" spellcheck="false" rows="{rows}">\n{escape(cell.source)}</textarea><button type="button" class="run" data-member="{key}" data-cell="{ident}" disabled>▶ Pokreni ćeliju</button><div class="output" id="out-{ident}" aria-live="polite">{saved_output(cell)}</div></div>')
            elif cell.cell_type == 'raw':
                parts.append('<pre>'+escape(cell.source)+'</pre>')
        parts.append('</section>')
    parts.append('''</main><script type="py" src="./runner.py" config='{"packages":["numpy","pandas","matplotlib","scipy","scikit-learn","sympy"]}'></script></body></html>''')
    dist = Path('dist'); dist.mkdir(exist_ok=True)
    (dist/'index.html').write_text('\n'.join(parts), encoding='utf-8')
    shutil.copyfile('runner.py', dist/'runner.py')
    (dist/'.nojekyll').touch()
    print('Generated dist/index.html')

if __name__ == '__main__':
    build()
