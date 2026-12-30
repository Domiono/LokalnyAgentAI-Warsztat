FILES={
'a.py':b'"""\nmodule documentation\n"""\nimport b\n',
'b.py':b'from c import thing\n',
'c.py':b'import a as alias\n',
'd.py':b'import a\nimport math\n# import d\n',
'held.py':b'x = """\nimport held\n"""\n'}
