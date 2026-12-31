FILES={
 "package.json":b'{"name":"synthetic-checkout","type":"module"}\n',
 "src/math.js":b"export function total(a,b){return a*b;}\nexport function fee(a){return a+2;}\nexport function display(a){return String(a);}\n",
 "src/api.js":b"import { total, fee, display } from './math.js';\r\nexport { display };\r\n",
 "src/main.js":b"import { total } from './api.js';\nexport function view(){return total(2,3);}\nthrow new Error('module must never be evaluated');\n",
 "src/report.js":b"import { fee as surcharge } from './api.js';\nexport function report(){return surcharge(4);}\n",
}
TARGET="src/api.js"
EXPECTED=FILES[TARGET].replace(b"export { display };",b"export { display, fee, total };")
ALT={
 "package.json":b'{"type":"module","private":true}\n',
 "lib/data.js":b"export function fetchValue(){return 5;}\nexport const statusCode = 200;\n",
 "api/index.js":b'import { fetchValue as readValue, statusCode } from "../lib/data.js";\nexport { statusCode };\n',
 "screen.js":b'import { readValue as read } from "./api/index.js";\nexport function render(){return read();}\n',
}
ALT_TARGET="api/index.js"
ALT_EXPECTED=ALT[ALT_TARGET].replace(b"export { statusCode };",b"export { statusCode, readValue };")
GOAL="Po rozdzieleniu modułów JavaScript strona nie uruchamia się, popraw to"
READ="Po podzieleniu plików JavaScript nie działa import, tylko sprawdź"
