import pathlib,hashlib,base64,json
p=pathlib.Path(__file__).parent;src=(p/'private_shell070.js').read_bytes();digest=base64.b64encode(hashlib.sha256(src).digest()).decode()
assert b'</script' not in src.lower()
csp=f"default-src 'none'; script-src 'sha256-{digest}' 'wasm-unsafe-eval'; worker-src blob:; connect-src 'none'; base-uri 'none'; form-action 'none'; frame-src 'none'; object-src 'none'"
html=(f"<!doctype html><meta charset=utf-8><meta http-equiv=\"Content-Security-Policy\" content=\"{csp}\"><script>".encode()+src+b"</script>")
(p/'scratch/shell.html').write_bytes(html)
r={'shell_sha256':hashlib.sha256(html).hexdigest(),'shell_bytes':len(html),'script_sha256':hashlib.sha256(src).hexdigest()}
(p/'scratch/shell-manifest.json').write_text(json.dumps(r,sort_keys=True));print(json.dumps(r,sort_keys=True))
