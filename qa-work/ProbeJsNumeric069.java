package pl.localagent.ai; import java.util.*; import java.nio.charset.StandardCharsets; public class ProbeJsNumeric069 { static String d(String s){return new String(Base64.getDecoder().decode(s),StandardCharsets.UTF_8);} static void ck(boolean ok){if(!ok)throw new AssertionError();} public static void main(String[] args)throws Exception {
Map<String,String> s0=new TreeMap<>();
s0.put("package.json",d("eyJuYW1lIjoic3ludGhldGljLWNhcnQiLCJ0eXBlIjoibW9kdWxlIn0K"));
s0.put("src/cost.js",d("ZXhwb3J0IGZ1bmN0aW9uIHRvdGFsKHJhdGUsIGRheXMpew0KICByZXR1cm4gcmF0ZSArIGRheXM7DQp9DQpleHBvcnQgZnVuY3Rpb24gZGVwb3NpdCh2YWx1ZSl7IHJldHVybiB2YWx1ZSArIDEwOyB9DQo="));
s0.put("tests/cost.test.js",d("aW1wb3J0IGFzc2VydCBmcm9tICdub2RlOmFzc2VydC9zdHJpY3QnOwppbXBvcnQge3RvdGFsLCBkZXBvc2l0fSBmcm9tICcuLi9zcmMvY29zdC5qcyc7CmFzc2VydC5zdHJpY3RFcXVhbCh0b3RhbCgyLDMpLDYpOwphc3NlcnQuZXF1YWwodG90YWwoNCw1KSwyMCk7CmFzc2VydC5lcXVhbCh0b3RhbCgwLDQpLDApOwphc3NlcnQuZXF1YWwoZGVwb3NpdCgyKSwxMik7CmFzc2VydC5lcXVhbChkZXBvc2l0KDUpLDE1KTsKYXNzZXJ0LmVxdWFsKGRlcG9zaXQoMCksMTApOwo="));
s0.put("tests/second.test.js",d("aW1wb3J0IGFzc2VydCBmcm9tICJub2RlOmFzc2VydC9zdHJpY3QiOwppbXBvcnQge3RvdGFsIGFzIGNoYXJnZX0gZnJvbSAiLi4vc3JjL2Nvc3QuanMiOwphc3NlcnQuZXF1YWwoY2hhcmdlKDgsMiksMTYpOwphc3NlcnQuZXF1YWwoY2hhcmdlKDIsMiksNCk7Cg=="));
JsNumericGoal069.Result r0=JsNumericGoal069.inspect(s0,"project","goal");ck(r0!=null&&r0.next!=null&&r0.path.equals("src/cost.js"));ck(r0.next.equals(d("ZXhwb3J0IGZ1bmN0aW9uIHRvdGFsKHJhdGUsIGRheXMpew0KICByZXR1cm4gcmF0ZSAqIGRheXM7DQp9DQpleHBvcnQgZnVuY3Rpb24gZGVwb3NpdCh2YWx1ZSl7IHJldHVybiB2YWx1ZSArIDEwOyB9DQo=")));
Map<String,String> a0=new TreeMap<>(s0);a0.put(r0.path,r0.next);ck(JsNumericGoal069.inspect(a0,"project","goal").next==null);
Map<String,String> s1=new TreeMap<>();
s1.put("package.json",d("eyJ0eXBlIjoibW9kdWxlIiwicHJpdmF0ZSI6dHJ1ZX0K"));
s1.put("lib/average.js",d("ZXhwb3J0IGZ1bmN0aW9uIGF2ZXJhZ2UoYSxiKSB7IHJldHVybiBhICsgYiAvIDI7IH0K"));
s1.put("average.spec.js",d("aW1wb3J0IGFzc2VydCBmcm9tICdub2RlOmFzc2VydC9zdHJpY3QnOwppbXBvcnQgeyBhdmVyYWdlIH0gZnJvbSAnLi9saWIvYXZlcmFnZS5qcyc7CmFzc2VydC5lcXVhbChhdmVyYWdlKDgsMiksNSk7CmFzc2VydC5lcXVhbChhdmVyYWdlKDEwLDApLDUpOwphc3NlcnQuZXF1YWwoYXZlcmFnZSgtOCwyKSwtMyk7CmFzc2VydC5lcXVhbChhdmVyYWdlKDEuNSwyLjUpLDIpOwo="));
JsNumericGoal069.Result r1=JsNumericGoal069.inspect(s1,"project","goal");ck(r1!=null&&r1.next!=null&&r1.path.equals("lib/average.js"));ck(r1.next.equals(d("ZXhwb3J0IGZ1bmN0aW9uIGF2ZXJhZ2UoYSxiKSB7IHJldHVybiAoYSArIGIpIC8gMjsgfQo=")));
Map<String,String> a1=new TreeMap<>(s1);a1.put(r1.path,r1.next);ck(JsNumericGoal069.inspect(a1,"project","goal").next==null);
ck(!JsNumericGoal069.same(-0.0,0.0));ck(!JsNumericGoal069.same(0.1+0.2,0.3));
System.out.println("PASS JVM exact two JS numeric candidates and strict Number equality"); }}
