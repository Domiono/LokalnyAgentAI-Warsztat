// Test-only Node Worker adapter for exact browser worker module. Not WebView.
import {parentPort,workerData} from "node:worker_threads";
globalThis.self=globalThis;
globalThis.postMessage=(msg,transfer=[])=>parentPort.postMessage(msg,transfer);
await import(workerData.workerUrl);
parentPort.on("message",data=>self.onmessage({data}));
parentPort.postMessage({kind:"ready"});
