FILES={
 "package.json":b'{"name":"synthetic-cart","type":"module"}\n',
 "src/cost.js":b"export function total(rate, days){\r\n  return rate + days;\r\n}\r\nexport function deposit(value){ return value + 10; }\r\n",
 "tests/cost.test.js":b"import assert from 'node:assert/strict';\nimport {total, deposit} from '../src/cost.js';\nassert.strictEqual(total(2,3),6);\nassert.equal(total(4,5),20);\nassert.equal(total(0,4),0);\nassert.equal(deposit(2),12);\nassert.equal(deposit(5),15);\nassert.equal(deposit(0),10);\n",
 "tests/second.test.js":b'import assert from "node:assert/strict";\nimport {total as charge} from "../src/cost.js";\nassert.equal(charge(8,2),16);\nassert.equal(charge(2,2),4);\n',
}
TARGET="src/cost.js";EXPECTED=FILES[TARGET].replace(b"return rate + days;",b"return rate * days;")
ALT={
 "package.json":b'{"type":"module","private":true}\n',
 "lib/average.js":b"export function average(a,b) { return a + b / 2; }\n",
 "average.spec.js":b"import assert from 'node:assert/strict';\nimport { average } from './lib/average.js';\nassert.equal(average(8,2),5);\nassert.equal(average(10,0),5);\nassert.equal(average(-8,2),-3);\nassert.equal(average(1.5,2.5),2);\n",
}
ALT_TARGET="lib/average.js";ALT_EXPECTED=ALT[ALT_TARGET].replace(b"return a + b / 2;",b"return (a + b) / 2;")
GOAL="W aplikacji JavaScript źle liczy kwoty, popraw to"
READ="Strona JavaScript źle liczy wynik, tylko sprawdź"
