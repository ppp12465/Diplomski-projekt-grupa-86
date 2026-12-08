import ast
import io
import traceback
from contextlib import redirect_stdout, redirect_stderr
from pyscript import document, when, display
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# One Python interpreter, separate global variables for each notebook.
namespaces = {}

@when('click', '.run')
def run_cell(event):
    button = event.currentTarget
    member = str(button.getAttribute('data-member'))
    cell = str(button.getAttribute('data-cell'))
    source = str(document.getElementById('code-'+cell).value)
    target = 'out-'+cell
    output = document.getElementById(target)
    output.replaceChildren()
    namespace = namespaces.setdefault(member, {'__name__': '__main__'})
    buffer = io.StringIO()
    button.disabled = True
    original_show = plt.show
    plt.close('all')

    def flush_text():
        text = buffer.getvalue()
        if text:
            pre = document.createElement('pre')
            pre.textContent = text
            output.appendChild(pre)
            buffer.seek(0)
            buffer.truncate(0)

    def show(*args, **kwargs):
        flush_text()
        for number in list(plt.get_fignums()):
            display(plt.figure(number), target=target)
            plt.close(number)

    def show_value(value):
        flush_text()
        display(value, target=target)

    namespace['display'] = show_value
    plt.show = show
    try:
        with redirect_stdout(buffer), redirect_stderr(buffer):
            tree = ast.parse(source, filename=cell, mode='exec')
            if tree.body and isinstance(tree.body[-1], ast.Expr):
                last = tree.body.pop()
                exec(compile(tree, cell, 'exec'), namespace)
                value = eval(compile(ast.Expression(last.value), cell, 'eval'), namespace)
                if value is not None:
                    show_value(value)
            else:
                exec(compile(tree, cell, 'exec'), namespace)
        show()
    except Exception:
        buffer.write(traceback.format_exc())
    finally:
        flush_text()
        plt.show = original_show
        plt.close('all')
        button.disabled = False

for button in document.querySelectorAll('.run'):
    button.disabled = False

document.getElementById('status').textContent = 'Python je spreman. Uredi kod i pokreni ćelije redom unutar pojedine bilježnice.'
