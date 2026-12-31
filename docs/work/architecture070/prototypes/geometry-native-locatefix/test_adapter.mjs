// Test-only Node Worker adapter; fail on any fetch/XHR rather than emulate success.
import {parentPort,workerData} from "node:worker_threads";
globalThis.self=globalThis;
globalThis.fetch=()=>{throw Error("unexpected network fetch")};
globalThis.XMLHttpRequest=class{constructor(){throw Error("unexpected XHR")}};
globalThis.postMessage=(msg,transfer=[])=>parentPort.postMessage(msg,transfer);
await import(workerData.workerUrl);
parentPort.on("message",data=>self.onmessage({data}));
parentPort.postMessage({kind:"ready"});
