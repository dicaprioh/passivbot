import compileall, pathlib, traceback
root = pathlib.Path('.').resolve()
errors = []
for p in root.rglob('*.py'):
    try:
        source = p.read_text(encoding='utf-8')
        compile(source, str(p), 'exec')
    except Exception as e:
        errors.append((str(p), traceback.format_exc()))

out = '\n\n'.join([f"FILE: {f}\n{t}" for f,t in errors])
with open('repo_syntax_errors.log','w',encoding='utf-8') as fo:
    fo.write(out)
print('Wrote repo_syntax_errors.log with', len(errors), 'errors')
