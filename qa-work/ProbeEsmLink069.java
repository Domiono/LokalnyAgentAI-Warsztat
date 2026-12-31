package pl.localagent.ai; import java.util.*; import java.nio.charset.StandardCharsets; public class ProbeEsmLink069 { static String d(String s){return new String(Base64.getDecoder().decode(s),StandardCharsets.UTF_8);} static void ck(boolean ok){if(!ok)throw new AssertionError();} public static void main(String[] args)throws Exception {
Map<String,String> s0=new TreeMap<>();
s0.put("package.json",d("eyJuYW1lIjoic3ludGhldGljLWNoZWNrb3V0IiwidHlwZSI6Im1vZHVsZSJ9Cg=="));
s0.put("src/math.js",d("ZXhwb3J0IGZ1bmN0aW9uIHRvdGFsKGEsYil7cmV0dXJuIGEqYjt9CmV4cG9ydCBmdW5jdGlvbiBmZWUoYSl7cmV0dXJuIGErMjt9CmV4cG9ydCBmdW5jdGlvbiBkaXNwbGF5KGEpe3JldHVybiBTdHJpbmcoYSk7fQo="));
s0.put("src/api.js",d("aW1wb3J0IHsgdG90YWwsIGZlZSwgZGlzcGxheSB9IGZyb20gJy4vbWF0aC5qcyc7DQpleHBvcnQgeyBkaXNwbGF5IH07DQo="));
s0.put("src/main.js",d("aW1wb3J0IHsgdG90YWwgfSBmcm9tICcuL2FwaS5qcyc7CmV4cG9ydCBmdW5jdGlvbiB2aWV3KCl7cmV0dXJuIHRvdGFsKDIsMyk7fQp0aHJvdyBuZXcgRXJyb3IoJ21vZHVsZSBtdXN0IG5ldmVyIGJlIGV2YWx1YXRlZCcpOwo="));
s0.put("src/report.js",d("aW1wb3J0IHsgZmVlIGFzIHN1cmNoYXJnZSB9IGZyb20gJy4vYXBpLmpzJzsKZXhwb3J0IGZ1bmN0aW9uIHJlcG9ydCgpe3JldHVybiBzdXJjaGFyZ2UoNCk7fQo="));
EsmLinkGoal069.Result r0=EsmLinkGoal069.inspect(s0,"project","goal");ck(r0!=null&&r0.next!=null&&r0.path.equals("src/api.js"));ck(r0.next.equals(d("aW1wb3J0IHsgdG90YWwsIGZlZSwgZGlzcGxheSB9IGZyb20gJy4vbWF0aC5qcyc7DQpleHBvcnQgeyBkaXNwbGF5LCBmZWUsIHRvdGFsIH07DQo=")));
Map<String,String> a0=new TreeMap<>(s0);a0.put(r0.path,r0.next);ck(EsmLinkGoal069.inspect(a0,"project","goal")==null);
Map<String,String> bad0=new TreeMap<>(s0);bad0.put("package.json","{\"type\":\"commonjs\",\"type\":\"module\"}");ck(EsmLinkGoal069.inspect(bad0,"project","goal").next==null);
Map<String,String> s1=new TreeMap<>();
s1.put("package.json",d("eyJ0eXBlIjoibW9kdWxlIiwicHJpdmF0ZSI6dHJ1ZX0K"));
s1.put("lib/data.js",d("ZXhwb3J0IGZ1bmN0aW9uIGZldGNoVmFsdWUoKXtyZXR1cm4gNTt9CmV4cG9ydCBjb25zdCBzdGF0dXNDb2RlID0gMjAwOwo="));
s1.put("api/index.js",d("aW1wb3J0IHsgZmV0Y2hWYWx1ZSBhcyByZWFkVmFsdWUsIHN0YXR1c0NvZGUgfSBmcm9tICIuLi9saWIvZGF0YS5qcyI7CmV4cG9ydCB7IHN0YXR1c0NvZGUgfTsK"));
s1.put("screen.js",d("aW1wb3J0IHsgcmVhZFZhbHVlIGFzIHJlYWQgfSBmcm9tICIuL2FwaS9pbmRleC5qcyI7CmV4cG9ydCBmdW5jdGlvbiByZW5kZXIoKXtyZXR1cm4gcmVhZCgpO30K"));
EsmLinkGoal069.Result r1=EsmLinkGoal069.inspect(s1,"project","goal");ck(r1!=null&&r1.next!=null&&r1.path.equals("api/index.js"));ck(r1.next.equals(d("aW1wb3J0IHsgZmV0Y2hWYWx1ZSBhcyByZWFkVmFsdWUsIHN0YXR1c0NvZGUgfSBmcm9tICIuLi9saWIvZGF0YS5qcyI7CmV4cG9ydCB7IHN0YXR1c0NvZGUsIHJlYWRWYWx1ZSB9Owo=")));
Map<String,String> a1=new TreeMap<>(s1);a1.put(r1.path,r1.next);ck(EsmLinkGoal069.inspect(a1,"project","goal")==null);
Map<String,String> bad1=new TreeMap<>(s1);bad1.put("package.json","{\"type\":\"commonjs\",\"type\":\"module\"}");ck(EsmLinkGoal069.inspect(bad1,"project","goal").next==null);
System.out.println("PASS JVM exact two ESM facade candidates, alias/constant, full graph, duplicate-manifest held"); }}
