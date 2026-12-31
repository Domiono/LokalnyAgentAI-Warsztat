"use strict";
(() => {
 const CHUNK=32768,MAX_WORKER=1000000,MAX_RESULT=480128;
 const hex=/^[a-f0-9]{64}$/,idre=/^[a-f0-9]{32}$/,base64=/^[A-Za-z0-9+/=]+$/;
 const digest=async b=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),x=>x.toString(16).padStart(2,"0")).join("");
 let port,init,worker=null,url=null,timer=null,closed=false,launching=false,seq=0,parts=[],chars=0,result="",outSeq=0,outCount=0,outSha="",outSize=0;
 function need(x){if(!x)throw Error("held")}
 function send(m){if(!closed)port.postMessage(JSON.stringify({...m,id:init.id}))}
 function close(){closed=true;if(timer!==null)clearTimeout(timer);if(worker!==null)worker.terminate();if(url!==null)URL.revokeObjectURL(url);if(port)port.close();parts=[];result=""}
 function held(){if(!closed&&init&&port)send({kind:"held"});close()}
 function bytesTo64(b){let s="";for(let i=0;i<b.length;i+=8192)s+=String.fromCharCode(...b.subarray(i,i+8192));return btoa(s)}
 function pushResult(){if(outSeq===outCount){send({kind:"done",sha:outSha,size:outSize});close();return}send({kind:"result_chunk",seq:outSeq,data:result.slice(outSeq*CHUNK,(outSeq+1)*CHUNK)})}
 async function launch(){
  const raw=Uint8Array.from(atob(parts.join("")),c=>c.charCodeAt(0));parts=[];need(raw.length===init.workerBytes&&await digest(raw)===init.workerSha);
  url=URL.createObjectURL(new Blob([raw],{type:"text/javascript"}));worker=new Worker(url,{type:"module"});
  timer=setTimeout(held,8000);worker.onerror=held;
  worker.onmessage=async e=>{try{
   const d=e.data;need(d.kind==="result"&&d.id===init.id&&d.data instanceof ArrayBuffer&&d.data.byteLength>=128&&d.data.byteLength<=MAX_RESULT&&hex.test(d.sha256));
   const b=new Uint8Array(d.data);need(await digest(b)===d.sha256);
   if(closed)return;worker.terminate();clearTimeout(timer);timer=null;
   outSha=d.sha256;outSize=b.length;result=bytesTo64(b);outCount=Math.ceil(result.length/CHUNK);
   send({kind:"result_start",sha:outSha,size:outSize,count:outCount});pushResult();
  }catch(_){held()}};
  worker.postMessage({kind:"run",id:init.id,source:init.source,sourceSha:init.sourceSha});
 }
 window.addEventListener("message",e=>{
  if(port||closed)return;
  try{
   init=JSON.parse(e.data);need(init.kind==="init"&&idre.test(init.id)&&hex.test(init.workerSha)&&hex.test(init.sourceSha)&&Number.isInteger(init.workerBytes)&&init.workerBytes>0&&init.workerBytes<=MAX_WORKER&&typeof init.source==="string"&&new TextEncoder().encode(init.source).length<=16384&&e.ports.length===1);
   port=e.ports[0];port.onmessage=async ev=>{try{
    if(closed)return;const d=JSON.parse(ev.data);need(d.id===init.id);
    if(d.kind==="cancel"){close();return}
    if(d.kind==="worker_chunk"){
     need(!launching&&worker===null&&d.seq===seq&&typeof d.data==="string"&&d.data.length>0&&d.data.length<=CHUNK&&base64.test(d.data));
     chars+=d.data.length;need(chars<=Math.ceil(init.workerBytes/3)*4);parts.push(d.data);send({kind:"ack",seq:seq++});
    }else if(d.kind==="worker_finish"){
     need(!launching&&worker===null&&d.count===seq&&chars===Math.ceil(init.workerBytes/3)*4);launching=true;await launch();
    }else if(d.kind==="result_ack"){need(result!==""&&d.seq===outSeq);outSeq++;pushResult()}
    else throw Error("scope");
   }catch(_){held()}};port.start();send({kind:"ready"});
  }catch(_){held()}
 },{once:true});
})();
