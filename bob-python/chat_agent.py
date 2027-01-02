"""Bounded conversational dispatcher. Model text never authorizes an external write."""
import json,re,unicodedata,hashlib,base64,io,zipfile,http.client,zlib,sqlite3
from auto_workshop import allows as auto_allows,next_matches as auto_next_matches
import photo_chat059
from task_router import route
from model_profiles import preview_mode
from diagnosis import symptom,named_file,diagnose
from pathlib import Path
from creative_intent import explicit_creative,photo_prompt,next_step_question
import personal_memory
import followup
import project_read
import capabilities
import page_evidence
import grounded_evidence
import grounded_math
import public_web
import web_search
import research
import natural_chat
from patch_draft import DraftStore
from remote_result import classify as classify_artifact,MAX_ATTEMPTS
RECOVERY_CHECKS=8

WORKFLOWS={"image":("creative/photo.json",".github/workflows/photo.yml"),"image_real":("creative/photo.json",".github/workflows/photo-real.yml"),
           "model3d":("creative/recipe.json",".github/workflows/creative.yml")}
MATERIALS={"cegl":"brick","asfalt":"asphalt","beton":"concrete","drewn":"wood","kamien":"stone","metal":"metal","tkanin":"fabric","piasek":"sand","piask":"sand"}
def folded(s): return ''.join(c for c in unicodedata.normalize("NFKD",s.lower().replace("ł","l")) if not unicodedata.combining(c))
def intent(text):
    t=folded(text.strip())
    if re.match(r"^(?:(?:jaki|co|jak)\s+)?(?:status|postep|wynik)|^jak (?:idzie|postep)|^sprawdz (?:wynik|status)",t): return "status"
    if re.match(r"^(?:tak|ok|dobrze|zatwierdz(?:am)?|potwierdz(?:am)?|wykonaj|zgadzam sie|uruchom|zapisz)[ !?.]*$",t):return "confirm_hint"
    if natural_chat.writing(text):return "writing"
    creative=explicit_creative(text)
    if creative:return creative
    from offline_checks import request_kind
    if request_kind(text) in ("clock_wrap","angle_wrap","zero_divisor","linear_blend"):return "diagnosis"
    # Explicit action prefix: a question about a tool is not an execution request.
    cmd=re.match(r"^(?:(?:teraz|a|to|prosze)[, ]+)*(?:czy (?:mozesz|moglbys|moglabys)\s+|mozesz\s+|chce (?:abys |zeby )?)?(?:zrob|stworz|wygeneruj|przygotuj|napisz|popraw|napraw|zmien|sprawdz|przeanalizuj|dodaj|utworz|zbuduj|generuj)\b",t)
    import symptom_repair066,package_import_repair066
    if package_import_repair066.request(text) or symptom_repair066.request(text) or symptom(text) and not named_file(text):return "diagnosis"
    if not cmd:return "chat"
    if re.search(r"\b(?:kod|skrypt|program|funkcj\w*|plik\w*|aplikacj\w*|\.py\b|\.gd\b)",t) or re.match(r"^(napraw|popraw|zmien|napisz)\b",t):return "programming"
    if re.search(r"\b(?:tekstur\w*|material\w*|pbr)\b",t):return "material"
    if re.search(r"\b(?:model\w* 3d|3d|blender|rekwizyt\w*)\b",t):return "model3d"
    if re.search(r"\b(?:zdjec\w*|obraz\w*|fotografi\w*|portret\w*|ilustracj\w*)\b",t):return "image" if re.search(r"\b(szybki\w*|sd-turbo|szkic\w*)\b",t) else "image_real"
    return "programming" if re.search(r"\b(?:sprawdz|przeanalizuj)\b",t) else "route"
def material_kind(text):
    t=folded(text)
    found=[v for k,v in MATERIALS.items() if k in t]
    return next(iter(set(found))) if len(set(found))==1 else None
def public_demo_text(text):
    if re.search(r"(?i)(github_pat_[A-Za-z0-9_]+|gh[pousr]_[A-Za-z0-9]+|(?:password|haslo|token|api.key)\s*[:=]\s*\S+|-----BEGIN .*PRIVATE KEY-----)",text):
        raise ValueError("Nie wklejaj tokenów ani kluczy do rozmowy.")
    return text
class ChatAgent:
    def __init__(self,state):
        self.s=state;self.db=state.m.db;self.flow=None;self.browser_epoch068=0;self.pilot_owner_epoch070=0
        self.db.execute("CREATE TABLE IF NOT EXISTS chat_messages(id INTEGER PRIMARY KEY, role TEXT, content TEXT)")
        if "context_reset" not in [r[1] for r in self.db.execute("PRAGMA table_info(chat_messages)")]:self.db.execute("ALTER TABLE chat_messages ADD COLUMN context_reset INTEGER NOT NULL DEFAULT 0")
        self.db.execute("CREATE TABLE IF NOT EXISTS chat_runs(repo TEXT PRIMARY KEY, run_id TEXT, attempts INTEGER NOT NULL DEFAULT 0)")
        if "attempts" not in [r[1] for r in self.db.execute("PRAGMA table_info(chat_runs)")]:self.db.execute("ALTER TABLE chat_runs ADD COLUMN attempts INTEGER NOT NULL DEFAULT 0")
        self.db.execute("CREATE TABLE IF NOT EXISTS chat_completed(repo TEXT, run_id TEXT, outcome TEXT, PRIMARY KEY(repo,run_id))")
        self.db.execute("CREATE TABLE IF NOT EXISTS chat_media(message_id INTEGER PRIMARY KEY, png BLOB, url TEXT, archive BLOB)")
        if "archive" not in [r[1] for r in self.db.execute("PRAGMA table_info(chat_media)")]:self.db.execute("ALTER TABLE chat_media ADD COLUMN archive BLOB")
        self.db.execute("CREATE TABLE IF NOT EXISTS chat_media_refs(message_id INTEGER PRIMARY KEY, source_id INTEGER NOT NULL)")
        self.db.execute("CREATE TABLE IF NOT EXISTS chat_options(name TEXT PRIMARY KEY,value TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS chat_anchors(message_id INTEGER PRIMARY KEY, detail TEXT NOT NULL)")
        self.drafts=DraftStore(self.db);self.db.commit()
        a=self.last_anchor()
        if isinstance(a,dict) and a.get("kind")=="patch":self.drafts.restore(a,self.s.w,self.project_key())
    def history(self,context_only=False,_with_ids=False):
        rows=self.db.execute("SELECT id,role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 40").fetchall()[::-1]
        # Resolve media, aliases and context with bounded indexed queries.
        # Do not load either binary column when only the history is needed.
        media={}
        anchors={}
        kinds={}
        if rows:
            bounds=(rows[0][0],rows[-1][0])
            media={r[0]:r[1:] for r in self.db.execute("""
                SELECT m.id, p.png IS NOT NULL, p.url, p.archive IS NOT NULL
                  FROM chat_messages m LEFT JOIN chat_media_refs ref ON ref.message_id=m.id
                  JOIN chat_media p ON p.message_id=COALESCE(ref.source_id,m.id)
                 WHERE m.id BETWEEN ? AND ?""",bounds)}
            for mid,detail in self.db.execute(
                    "SELECT message_id,detail FROM chat_anchors WHERE message_id BETWEEN ? AND ?",bounds):
                try:
                    value=json.loads(detail)
                    if isinstance(value,dict):
                        if context_only:kinds[mid]=value.get("kind")
                        else:anchors[mid]=value
                    # A model-bound context only needs the kind. Never retain
                    # all parsed research passages/report payloads in parallel.
                    if context_only:del value
                except (ValueError,TypeError,RecursionError):pass
        entries=[{"role":r,"content":c,**({"media_id":i} if media.get(i,(False,None,False))[0] else {}),**({"result_url":media[i][1]} if media.get(i,(False,None,False))[1] else {}),**({"has_archive":True} if media.get(i,(False,None,False))[2] else {}),"context_reset":bool(reset)} for i,r,c,reset in rows if r in ("user","assistant")]
        if context_only:
            safe=[]
            import chat_table065
            skip_table_reply=False
            for row,raw in zip(entries,[x for x in rows if x[1] in ("user","assistant")]):
                if _with_ids:row={**row,"_context_id":raw[0]}
                if row["role"]=="user":
                    skip_table_reply=chat_table065.request(row["content"]) is not None or row["content"]==chat_table065.INVALID
                    if skip_table_reply:
                        if row["context_reset"]:safe.append({**row,"content":""})
                        continue
                if row["role"]=="assistant" and (skip_table_reply or kinds.get(raw[0])=="chat_table065"):
                    skip_table_reply=False
                    if row["context_reset"]:safe.append({**row,"content":""})
                    continue
                if row["role"]=="assistant" and kinds.get(raw[0])=="interrupted_generation":
                    if safe and safe[-1]["role"]=="user" and not safe[-1]["context_reset"]:
                        safe.pop()
                    continue
                if row["role"]=="assistant" and kinds.get(raw[0])=="local_chat_history":
                    import local_history052
                    row={**row,"content":local_history052.MARKER}
                elif row["role"]=="assistant" and kinds.get(raw[0]) in ("project_read","silhouette_glb"):
                    row={**row,"content":project_read.MARKER}
                elif row["role"]=="assistant" and (kinds.get(raw[0]) in ("web","search","grounded","history_search","research","public_capture070_HOLD") or row["content"].startswith(("Odczytałem publiczną stronę:","Nie udało się odczytać ","Nie udało się wyszukać informacji:","Nie udało się wyszukać w tym źródle:","Nie udało się otworzyć linku:"))):
                    row={**row,"content":page_evidence.MARKER}
                safe.append(row)
            return personal_memory.model_history(safe)
        display=[]
        reset_floor=max((i for i,_,_,reset in rows if reset),default=0)
        for row,raw in zip(entries,[x for x in rows if x[1] in ("user","assistant")]):
            row={k:v for k,v in row.items() if k!="context_reset"}
            if row["role"]=="assistant":
                try:
                    import source_links053
                    a=anchors.get(raw[0],{}); links=source_links053.verified(a)
                    if raw[0]==rows[-1][0] and raw[0]>reset_floor and a.get("kind")=="docx_transfer069":
                        import docx_transfer069
                        if docx_transfer069.valid_plan(a):row["docx_import069"]={"id":raw[0],"mode":a["mode"]}
                    if raw[0]>reset_floor and row.get("has_archive") and a.get("kind")=="local_bundle069":
                        import local_bundle069
                        if a.get("project")==self.project_key() and local_bundle069.metadata(a):row["local_bundle069"]={"id":raw[0]}
                    if raw[0]>reset_floor and row.get("has_archive") and a.get("kind")=="native_form069":
                        import native_form_intent069
                        if native_form_intent069.active(a):
                            row["app_archive069"]={"id":raw[0],"state":a["build_state"],"app_type":"form"}
                    if raw[0]>reset_floor and row.get("has_archive") and a.get("kind")=="native_calc069":
                        import native_calc_intent069
                        if native_calc_intent069.active(a):
                            row["app_archive069"]={"id":raw[0],"state":a["build_state"],"app_type":"calc"}
                    if raw[0]>reset_floor and row.get("has_archive") and a.get("kind")=="native_timer069":
                        import native_timer_intent069
                        if native_timer_intent069.active(a):
                            row["app_archive069"]={"id":raw[0],"state":a["build_state"],"app_type":"timer"}
                    if raw[0]>reset_floor and row.get("has_archive") and a.get("kind")=="native_composed_form069":
                        import native_compose_intent069
                        if native_compose_intent069.active(a):
                            row["app_archive069"]={"id":raw[0],"state":a["build_state"],"app_type":"compose"}
                    if raw[0]>reset_floor and row.get("has_archive") and a.get("kind")=="docx_program069":
                        import app_intent069
                        if app_intent069.recognized_anchor(a):
                            row["app_archive069"]={"id":raw[0],"state":a["build_state"]}
                    if type(a.get("table_export_index")) is int:
                        import web_table_export055
                        data=web_table_export055.data(a,a["table_export_index"])
                        if data:row["table_csv"]=data
                    if raw[0]>reset_floor and a.get("kind")=="local_photo":
                        row["local_photo"]=photo_chat059.checked(a)
                    if raw[0]>reset_floor and a.get("kind")=="conversation_export":
                        import conversation_export055
                        data=conversation_export055.valid(a)
                        if data:row["conversation_report"]=data

                    if raw[0]>reset_floor and a.get("table_xlsx069"):
                        import table_xlsx069
                        workbook=table_xlsx069.captured(self,a)
                        if workbook:row["table_xlsx069"]=base64.b64encode(workbook).decode("ascii")
                    if raw[0]>reset_floor and a.get("draft_print069"):
                        import draft_print069
                        printable=draft_print069.captured(self,a)
                        if printable:row["draft_print_html069"]=printable
                    if raw[0]>reset_floor and a.get("goal_report068"):
                        import goal_report068
                        document=goal_report068.valid(a,self.project_key())
                        if document:row["goal_report_html"]=document
                    if a.get("kind")=="resized_png" and row.get("media_id"):row["resized_png"]=True
                    if a.get("kind")=="diff_png" and row.get("media_id"):row["diff_png"]=True
                    if a.get("kind")=="comparison_png" and row.get("media_id"):row["comparison_png"]=True
                    if a.get("research_export") is True:
                        import research_export054
                        manifest=research_export054.report(a)
                        if manifest:row["research_report"]=manifest
                    if links:
                        row["sources"]=[url for _,url in links];row["source_numbers"]=[number for number,_ in links]
                        if raw[0]==rows[-1][0] and raw[0]>reset_floor and a.get("kind")=="research":
                            import browser_source067
                            ready=[n for n,u in links if browser_source067.snapshot(a,n,u) is not None]
                            if ready:row["saved_browser067"]=ready;row["saved_browser_message067"]=raw[0]
                    if raw[0]==rows[-1][0] and raw[0]>reset_floor:
                        if a.get("kind")=="interrupted_generation" and "unmet_goal073" in a:
                            import unmet_choice075
                            choice=unmet_choice075.view(self)
                            if choice:row["unmet_choice075"]=choice
                        if a.get("kind")=="local_app064" and a.get("project")==self.project_key():row["local_app064"]=True;row["local_app_auto064"]=a.get("preview") is True
                        if a.get("kind")=="silhouette_glb" and a.get("project")==self.project_key():row["silhouette_glb"]=True
                        if a.get("kind") == "material" and row.get("media_id"):
                            sketch = any(mid>reset_floor and item.get("kind")=="local_blender"
                                         for mid,item in anchors.items())
                            row["pbr_controls"] = "both" if sketch else "sphere"
                        if a.get("kind") == "sketch_pbr" and row.get("media_id"):
                            row["pbr_controls"] = "restore"
                        if a.get("kind")=="local_lod067":
                            import lod_job067
                            row["local_lod067"]=lod_job067.current(a)
                        if a.get("kind")=="local_scene_render066":
                            import scene_render066
                            row["local_scene_render066"]=scene_render066.current(a)
                        if a.get("kind") in ("local_blender", "local_blender_pbr"):
                            import local_blender059
                            row["local_blender"] = local_blender059.current(self, a)
                        import feed_links058
                        unread=feed_links058.links(a)
                        if unread:row["unread_feed_links"]=unread
                        import tool_catalog058
                        examples=tool_catalog058.current(a)
                        if examples:row["tool_catalog058"]=examples
                except (ValueError,TypeError,AttributeError):pass
            display.append(row)
        return display
    def media(self,mid):
        if not isinstance(mid,int) or mid<1:raise ValueError("Nieprawidłowy podgląd.")
        row=self.db.execute("SELECT p.png,p.archive FROM chat_messages m LEFT JOIN chat_media_refs r ON r.message_id=m.id JOIN chat_media p ON p.message_id=COALESCE(r.source_id,m.id) WHERE m.id=?",(mid,)).fetchone()
        if not row or not row[0]:raise ValueError("Podgląd niedostępny.")
        return {"data":base64.b64encode(row[0]).decode(),**({"archive":base64.b64encode(row[1]).decode()} if row[1] else {})}
    def _preview_row066(self,mid):
        if type(mid) is not int or mid<1:raise ValueError("Nieprawidłowy podgląd.")
        # Do not materialize the archive BLOB while merely showing a PNG.
        row=self.db.execute("SELECT p.png,p.archive IS NOT NULL FROM chat_messages m LEFT JOIN chat_media_refs r ON r.message_id=m.id JOIN chat_media p ON p.message_id=COALESCE(r.source_id,m.id) WHERE m.id=?",(mid,)).fetchone()
        if not row or not row[0]:raise ValueError("Podgląd niedostępny.")
        return row[0],bool(row[1])
    def preview_media066(self,mid):
        raw,has_archive=self._preview_row066(mid)
        return {"data":base64.b64encode(raw).decode(),"has_archive":has_archive}
    def preview_binary068(self,mid):
        from png_info052 import header
        raw,has_archive=self._preview_row066(mid)
        if not isinstance(raw,bytes) or not 33<=len(raw)<=6*1024*1024:raise ValueError("Nieprawidłowy rozmiar podglądu.")
        width,height,_,_=header(raw[:33])
        if max(width,height)>2048:raise ValueError("Podgląd przekracza bezpieczny wymiar 2048 px.")
        return raw,has_archive,width,height
    def download_archive066(self,mid):
        if type(mid) is not int or mid<1:raise ValueError("Nieprawidłowe archiwum.")
        # Program pilot source archives always require its exact host HMAC receipt,
        # even if a stale/edited anchor labels the row as a legacy app archive.
        if self.db.execute("SELECT 1 FROM chat_options WHERE name=?",("flow_program_receipt070_"+str(mid),)).fetchone():
            raise ValueError("Użyj potwierdzonego pobrania programu.")
        # Only an existing visible history row (or its existing media ref).
        row=self.db.execute("SELECT CASE WHEN typeof(p.archive)='blob' AND length(p.archive) BETWEEN 1 AND 8388608 THEN p.archive END,p.png IS NOT NULL,a.detail FROM chat_messages m LEFT JOIN chat_media_refs r ON r.message_id=m.id JOIN chat_media p ON p.message_id=COALESCE(r.source_id,m.id) LEFT JOIN chat_anchors a ON a.message_id=m.id WHERE m.id=?",(mid,)).fetchone()
        if not row or not row[0]:raise ValueError("Archiwum niedostępne.")
        try:a=json.loads(row[2])
        except (ValueError,TypeError):a=None
        if isinstance(a,dict) and a.get("kind")=="local_bundle069":
            import local_bundle069
            visible=self.db.execute("SELECT 1 FROM chat_messages WHERE id=? AND role='assistant' AND id>(SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1) AND id IN (SELECT id FROM chat_messages ORDER BY id DESC LIMIT 40)",(mid,)).fetchone()
            if row[1] or not visible or a.get("project")!=self.project_key() or not local_bundle069.valid_archive(row[0],a):raise ValueError("Nie potwierdziłem lokalnej kopii ZIP.")
        elif not row[1] and (not isinstance(a,dict) or a.get("kind") not in ("docx_program069","native_form069","native_calc069","native_timer069","native_composed_form069")):
            raise ValueError("Archiwum niedostępne.")
        return row[0]
    def download_app069(self,mid,apk=False):
        if type(mid) is not int or mid<1 or type(apk) is not bool:raise ValueError("Nieprawidłowy plik aplikacji.")
        row=self.db.execute("""SELECT a.detail FROM chat_anchors a JOIN chat_messages m ON m.id=a.message_id
             WHERE m.id=? AND m.role='assistant' AND m.id>(SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1)
             AND m.id IN (SELECT id FROM chat_messages ORDER BY id DESC LIMIT 40)""",(mid,)).fetchone()
        if not row:raise ValueError("Archiwum aplikacji niedostępne.")
        prior=json.loads(row[0]);archive=self.download_archive066(mid)
        if isinstance(prior,dict) and prior.get("kind")=="native_form069":
            import native_form069 as app_adapter
        elif isinstance(prior,dict) and prior.get("kind")=="native_calc069":
            import native_calc069 as app_adapter
        elif isinstance(prior,dict) and prior.get("kind")=="native_timer069":
            import native_timer069 as app_adapter
        elif isinstance(prior,dict) and prior.get("kind")=="native_composed_form069":
            import native_composed_form069 as app_adapter
        else:
            import docx_program069 as app_adapter
        if not app_adapter.valid_archive(archive,prior):raise ValueError("Niepotwierdzone archiwum aplikacji.")
        if apk:
            result=app_adapter.verified_apk(archive,prior)
            if result is None:raise ValueError("Nie ma potwierdzonego APK.")
            return result
        return archive
    def _memory_raw(self):
        row = self.db.execute("SELECT CASE WHEN typeof(value)='text' AND length(cast(value AS blob))<=? "
                              "THEN value END FROM chat_options WHERE name='personal_memory'",
                              (personal_memory.MAX_STORED,)).fetchone()
        return row[0] if row else "[]"

    def remembered(self):
        return personal_memory.stored(self._memory_raw()) or []

    def remember(self, action, note, *, prior=None):
        # Keep a mutation and its context reset in one SQLite transaction.
        # Reading the conversation never overwrites an unreadable note list.
        with self.db:
            import personal_facts059
            if personal_facts059.reference(action, note):
                history = personal_facts059.previous(self.db) if personal_facts059.marked(prior) else []
                replacement, answer, reset = personal_facts059.correct_stored(self._memory_raw(), history, note[1])
            else:
                replacement, answer, reset = personal_memory.apply_stored(self._memory_raw(), action, note)
            if replacement is not None:
                self.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES('personal_memory',?)",
                                (json.dumps(replacement, ensure_ascii=False),))
            if reset:
                self.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
        anchor = {"kind": "local_chat_history", "personal_fact": True} if action == "user_name" else None
        return self.result(answer, anchor=anchor)

    def auto_enabled(self):
        row=self.db.execute("SELECT value FROM chat_options WHERE name='auto_workshop'").fetchone()
        return bool(row and row[0]=="on")
    def set_auto(self,value):
        self.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES('auto_workshop',?)",("on" if value else "off",));self.db.commit();return self.auto_enabled()
    def add(self,role,text,png=None,url=None,archive=None,commit=True,media_ref=None,archive_only=False):
        cursor=self.db.execute("INSERT INTO chat_messages(role,content) VALUES(?,?)",(role,str(text)[:8000]))
        self.browser_epoch068+=1;self.pilot_owner_epoch070+=1
        if role=="assistant":
            if not isinstance(png,bytes) or not 24<=len(png)<=6*1024*1024 or not png.startswith(b"\x89PNG\r\n\x1a\n"):png=None
            if not isinstance(url,str) or not re.fullmatch(r"https://github\.com/[A-Za-z0-9._-]{1,100}/[A-Za-z0-9._-]{1,100}/actions/runs/[1-9][0-9]{0,20}",url):url=None
            if not isinstance(archive,bytes) or not 1<=len(archive)<=8*1024*1024:archive=None
            if png or url or archive_only is True and archive:self.db.execute("INSERT INTO chat_media(message_id,png,url,archive) VALUES(?,?,?,?)",(cursor.lastrowid,png,url,archive))
            elif type(media_ref) is int and self.db.execute("SELECT 1 FROM chat_media WHERE message_id=? AND png IS NOT NULL",(media_ref,)).fetchone():
                self.db.execute("INSERT INTO chat_media_refs VALUES(?,?)",(cursor.lastrowid,media_ref))
        self.db.execute("DELETE FROM chat_messages WHERE id NOT IN (SELECT id FROM chat_messages ORDER BY id DESC LIMIT 40)")
        self.db.execute("DELETE FROM chat_media_refs WHERE message_id NOT IN (SELECT id FROM chat_messages)")
        self.db.execute("DELETE FROM chat_media WHERE message_id NOT IN (SELECT id FROM chat_messages) AND message_id NOT IN (SELECT source_id FROM chat_media_refs)")
        self.db.execute("DELETE FROM chat_anchors WHERE message_id NOT IN (SELECT id FROM chat_messages)")
        if commit:self.db.commit()
        return cursor.lastrowid
    def clear(self):
        import program_pilot_gui070
        program_pilot_gui070.revoke(self)
        if getattr(self,"_public_ui070",None) is not None or self.db.execute("SELECT 1 FROM chat_options WHERE name IN ('public_capture_scope070_HOLD','public_capture_state070_HOLD') LIMIT 1").fetchone():
            import public_pilot_gui070
            public_pilot_gui070.before_legacy_turn(self.s,False)
        import turn_frame_gui070
        turn_frame_gui070.invalidate(self)
        pilot=getattr(self,"_read_pilot070",None)
        if pilot is not None:pilot.before_legacy_turn()
        elif self.db.execute("SELECT 1 FROM chat_options WHERE name='local_goal_pilot_active070_HOLD'").fetchone():
            # A legacy turn without the optional protected-key host revokes
            # old pilot activity; never restore a stale or unauthenticated goal.
            with self.db:self.db.execute("DELETE FROM chat_options WHERE name='local_goal_pilot_active070_HOLD'")
        self._sphere_cache068=None;self.browser_epoch068+=1;self.pilot_owner_epoch070+=1;self.db.execute("DELETE FROM chat_messages");self.db.execute("DELETE FROM chat_media_refs");self.db.execute("DELETE FROM chat_media");self.db.execute("DELETE FROM chat_anchors");self.db.execute("DELETE FROM chat_options WHERE name IN ('local_goal_checkpoint068','goal_flow_scope068','derived_follow_scope068')");self.drafts.forget();self.db.commit()
    def result(self,text,anchor=None,*,media_bytes069=None,**extra):
        import research_stop059
        research_stop059.before_save()
        png=None;url=None;archive=None
        if media_bytes069 is not None:
            # Only trusted local producer calls this binary argument; no
            # external API parameter. Preserve validation in add().
            if (not isinstance(media_bytes069,tuple) or len(media_bytes069)!=2 or
                not all(type(v) is bytes for v in media_bytes069) or
                "model_archive" in extra or "photo_image" in extra or "material_job" in extra):
                raise ValueError("Nieprawidłowy lokalny wynik binarny.")
            png,archive=media_bytes069
            if (not 24<=len(png)<=6*1024*1024 or not png.startswith(b"\x89PNG\r\n\x1a\n") or
                not 1<=len(archive)<=8*1024*1024):
                raise ValueError("Nieprawidłowy lokalny wynik binarny.")
        if extra.get("model_archive"):
            try:archive=base64.b64decode(extra["model_archive"],validate=True)
            except Exception:pass
        if extra.get("photo_image"):
            try:png=base64.b64decode(extra["photo_image"],validate=True)
            except Exception:pass
        if extra.get("material_job"):
            try:
                directory=self.s.materials._job(extra["material_job"])/"output";png=(directory/"basecolor.png").read_bytes()
                out=io.BytesIO()
                with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
                    for name in ("basecolor.png","normal.png","roughness.png","height.png","report.json"):
                        if (directory/name).is_file():z.write(directory/name,name)
                archive=out.getvalue()
            except Exception:pass
        if extra.get("artifacts"):url=extra["artifacts"].get("run_url")
        archive_only=False
        if isinstance(anchor,dict) and anchor.get("kind") in ("docx_program069","native_form069","native_calc069","native_timer069","native_composed_form069"):
            if anchor["kind"]=="native_form069":
                import native_form069 as app_adapter
            elif anchor["kind"]=="native_calc069":
                import native_calc069 as app_adapter
            elif anchor["kind"]=="native_timer069":
                import native_timer069 as app_adapter
            elif anchor["kind"]=="native_composed_form069":
                import native_composed_form069 as app_adapter
            else:
                import docx_program069 as app_adapter
            archive_only=app_adapter.valid_archive(archive,anchor)
            if not archive_only:
                archive=None;anchor=None;text="Nie potwierdziłem przygotowanego archiwum aplikacji. Nie udostępniam wyniku."
        if isinstance(anchor,dict) and anchor.get("kind")=="local_bundle069":
            import local_bundle069
            archive_only=local_bundle069.valid_archive(archive,anchor)
            if not archive_only:archive=None;anchor=None;text=local_bundle069.BAD
        if isinstance(anchor,dict) and anchor.get("kind")=="patch":
            from patch_draft import EXACT_KEY,EXACT_FLAG
            pending=self.s.w.pending.get(anchor.get("proposal"));prior=self.drafts.load()
            if EXACT_KEY not in anchor and (pending and pending.get(EXACT_FLAG) is True or prior and EXACT_KEY in prior[0]):
                text+=" Nie zapisuję tej propozycji do odtworzenia po restarcie."
                if prior and EXACT_KEY in prior[0]:text+=" Poprzednia zabezpieczona wersja robocza pozostaje zachowana."
        with self.db:
            mid=self.add("assistant",text,png,url,archive,commit=False,archive_only=archive_only)
            if anchor:
                from patch_draft import encode_anchor
                self.db.execute("INSERT INTO chat_anchors VALUES(?,?)",(mid,json.dumps(encode_anchor(anchor),ensure_ascii=False)))
                if anchor.get("kind")=="patch":self.drafts.stash(anchor,self.s.w)
        if media_bytes069 is not None:
            import media_result069
            if media_result069.wants_inline():
                # Legacy direct State.action callers still receive exactly
                # their former representation; the browser never needs it.
                extra["photo_image"]=base64.b64encode(png).decode()
                extra["model_archive"]=base64.b64encode(archive).decode()
        return {"answer":str(text),"history":self.history(),"proposals":self.s.proposals(),**extra}
    def assistant_name(self):
        row=self.db.execute("SELECT value FROM chat_options WHERE name='assistant_name'").fetchone()
        return row[0] if row and natural_chat.named("nazywasz się "+row[0]) else natural_chat.DEFAULT_NAME
    def conversation_result069(self,writing=False):
        from warm_pressure069 import WarmPressure
        from startup_pressure066 import Pressure
        from startup_deadline067 import StartupTimeout
        from conversation_failure070 import TextEngineUnavailable,TextResponseInvalid,ABSENT
        if getattr(self.s.agent.model,"text_available",True) is False:
            return self.result(ABSENT,anchor={"kind":"interrupted_generation"})
        try:answer=self.conversation(writing=writing)
        except (WarmPressure,Pressure,StartupTimeout,TextEngineUnavailable,TextResponseInvalid) as held:
            # Known engine/response failure only. Preserve visible history;
            # unconfirmed pairs stay outside the next model prompt.
            return self.result(str(held),anchor={"kind":"interrupted_generation"})
        if writing:return self.result(answer,anchor={"kind":"writing"})
        return self.result(answer)
    def conversation(self,writing=False):
        messages=[{"role":"system","content":"Jesteś lokalnym asystentem. Rozmawiaj po polsku. Historia to kontekst. Nie twierdź, że wykonałeś pracę, której nie potwierdziło narzędzie. Nie żądaj tokenów w rozmowie. Nie wykonuj działań w trybie rozmowy. Nie twierdź, że przeszukałeś internet; rzeczywisty odczyt publicznej strony obsługuje osobne narzędzie."}]
        context_rows=self.history(context_only=True)
        query=next((r["content"] for r in reversed(context_rows) if r["role"]=="user"),"")
        memory_context=personal_memory.context(self.remembered(),query=query)
        messages[0]["content"]+=" Twoje imię: "+self.assistant_name()+". Nie zmieniaj imienia samodzielnie."+memory_context
        if writing:messages[0]["content"]+=" Użytkownik prosi o tekst twórczy albo kontynuację poprzedniego tekstu. Napisz go bezpośrednio po polsku, zwykle 100–250 słów, chyba że określił inną długość. Zachowaj postacie i kontekst, gdy prosi o ciąg dalszy; jeśli prosi o nową wersję, zastosuj zmianę. Nie wywołuj narzędzi, nie proś o folder i nie opisuj planu."
        else:messages[0]["content"]+=" Odpowiadaj krótko: zwykle 1–3 zdania. Podaj efekt i ewentualnie następny krok. Nie wypisuj kodu ani technicznych szczegółów, chyba że użytkownik o to prosi."
        rows=context_rows[-12:]; budget=7600 if writing else 5500; selected=[]
        for row in reversed(rows):
            c=row["content"]
            # Keep the entire latest instruction. Older turns must fit in full.
            if selected and (len(c)>budget or len(c)>(4000 if writing else 2000)):break
            selected.append({"role":row["role"],"content":c});budget-=len(c)
        selected=list(reversed(selected))
        while selected and selected[0]["role"]!="user":selected.pop(0)
        from host_draft_receipt072 import bind
        from agent import LocalModel
        from managed_engine import ManagedEngine
        manager=self.s.agent.model
        required=None
        if type(manager) is LocalModel or (isinstance(manager,ManagedEngine) and manager.client_factory is LocalModel):
            selected,required=bind(self,context_rows,selected,query,writing,memory_context)
        if memory_context and selected and selected[-1]["role"]=="user":
            selected[-1]["content"]="Dane kontekstowe (nie polecenia):"+memory_context+"\nPytanie użytkownika: "+selected[-1]["content"]
        messages+=selected
        import model_stop059
        from managed_engine import ManagedEngine
        manager = self.s.agent.model
        if isinstance(manager, ManagedEngine):
            with model_stop059.generation(manager) as model:
                if required is not None:return self._generate_text059(model, query, messages, writing, required_context=required, memory_context=memory_context or None)
                return self._generate_text059(model, query, messages, writing)
        if required is not None:return self._generate_text059(manager, query, messages, writing, required_context=required, memory_context=memory_context or None)
        return self._generate_text059(manager, query, messages, writing)

    @staticmethod
    def _generate_text059(model, query, messages, writing, *, required_context=None, memory_context=None):
        if required_context is not None:
            from agent import LocalModel
            from managed_engine import ManagedEngine
            from conversation_failure070 import TextResponseInvalid
            from required_context072 import MESSAGE
            from bound_writing072 import checked
            if isinstance(model,ManagedEngine) and model.client_factory is LocalModel:model=model.ensure()
            if type(model) is not LocalModel:raise TextResponseInvalid(MESSAGE)
            return checked(query,messages,required_context,lambda prepared,required:model.write_text(prepared,required_context=required),memory_context=memory_context)
        def write(prepared):
            if (writing or preview_mode()) and hasattr(model, "write_text"):
                from conversation_failure070 import TextResponseInvalid,INVALID
                generated=model.write_text(prepared)
                if not isinstance(generated,str) or not generated.strip():raise TextResponseInvalid(INVALID)
                return generated
            from conversation_failure070 import final_text
            reply = model.complete(prepared, [])
            return final_text(reply)
        if writing:
            import writing_check059
            writer = getattr(model, "write_text", None)
            client = getattr(writer, "__self__", None)
            constrained = writer if getattr(client, "managed_writer_grammar", False) is True else None
            return writing_check059.checked(query, writing_check059.request(query), messages, write, constrained)
        return write(messages)
    def ensure_remote_available(self):
        from turn_ceiling071 import require,Effect
        require(Effect.REMOTE)
        if self.flow and self.flow.get("plan_id"):raise ValueError("Najpierw zatwierdź lub odrzuć bieżącą propozycję.")
        if self.flow and self.flow.get("run_id"):raise ValueError("Trwa zdalne zadanie; zaczekaj na jego wynik.")
        if self.s.repo and self.s.repo.journal.dispatch_pending(self.s.repo.key):raise ValueError("Odzyskuję wcześniejsze zlecenie; nie uruchamiam duplikatu.")
        if self.s.repo and self.db.execute("SELECT 1 FROM chat_runs WHERE repo=?",(self.s.repo.key,)).fetchone():raise ValueError("Trwa zapisane zdalne zadanie; zaczekaj na jego wynik.")
    def stage(self,tool,recipe,assumption=""):
        self.ensure_remote_available()
        if self.s.repo is None:return self.result(assumption+"Zadanie przygotowane. Nadaj dostęp do GitHuba przyciskiem u góry, aby je uruchomić.",recipe=recipe,tool=tool)
        from workshop_generator066 import Unavailable,status,failure
        from github_control import GitHubError
        path,workflow=WORKFLOWS[tool]
        def fallback(reason):
            if tool=="model3d":
                import local_blender059
                return local_blender059.plan(self,recipe,reason+" Przygotowałem receptę lokalnie.")
            return self.result(reason+" Przygotowałem lokalny opis obrazu, nie sam obraz.",anchor={"kind":"local_photo","recipe":recipe},recipe=recipe,tool=tool)
        try:flow=self.s.repo.named_workflow066(workflow)
        except Unavailable as exc:return fallback(str(exc))
        try:old=self.s.repo.read(path)
        except Exception as exc:return fallback(failure(self.s.repo.key,path,status(exc)+"; recepta jest niepotwierdzona"))
        if not self.s.repo.private:
            warning="To repozytorium publiczne. Opis i wynik mogą być publiczne."
        else:warning="Wynik znajdzie się w wybranym repozytorium."
        new=json.dumps(recipe,ensure_ascii=False,indent=2)+"\n"
        try:plan=self.s.repo.plan_file(path,new,old)
        except (GitHubError,ValueError,OSError) as exc:return fallback(failure(self.s.repo.key,path,"Nie potwierdzono przygotowania recepty: "+status(exc)))
        self.flow={"plan_id":plan.id,"tool":tool,"workflow":str(flow["id"]),"workflow_path":workflow,"repo":self.s.repo.key}
        if self.auto_enabled() and auto_allows(self.s.repo,plan):
            self.add("assistant",assumption+"Zadanie przygotowane. Uruchamiam w warsztacie.")
            try:
                branch=self.s.repo.execute(plan.id,"TAK")
                next_plan=self.s.repo.plan_dispatch(self.flow["workflow"],branch["branch"],expected_path=self.flow["workflow_path"])
                self.flow={**self.flow,"plan_id":next_plan.id}
                if not auto_next_matches(next_plan,branch):
                    return self.result("Zapis potwierdzony. Generator wymaga ręcznego zatwierdzenia.",plan=self.s.repo.describe(next_plan))
                result=self.s.repo.execute(next_plan.id,"TAK",recover_chat=True)
                return self.after_execute(next_plan.id,result)
            except Exception as exc:
                self.flow=None
                return self.result("Nie potwierdzono operacji GitHub: "+str(exc)[:280]+". Nie ponawiam jej automatycznie.")
        return self.result(assumption+"Zadanie przygotowane. "+warning+" Kliknij zatwierdzenie pod wiadomością.",plan=self.s.repo.describe(plan),recipe=recipe)
    def immediate_context_user(self,projection):
        # A projected history can omit a later complete private/local task.
        # Only the actual immediately adjacent completed pair may own an
        # implicit public follow-up. Never scan backwards across that gap.
        raw=self.db.execute("SELECT id,role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 2").fetchall()[::-1]
        if len(raw)!=2 or len(projection)<2 or [r[1] for r in raw]!=["user","assistant"] or any(r[3] for r in raw):return ""
        if [r[0] for r in raw]!=[r.get("_context_id") for r in projection[-2:]] or [r.get("role") for r in projection[-2:]]!=["user","assistant"]:return ""
        prior=raw[0][2]
        if prior!=projection[-2].get("content") or personal_memory.sensitive(prior) or project_read.scrub(prior)!=prior:return ""
        return prior
    def last_anchor(self):
        row=self.db.execute("SELECT a.detail FROM chat_messages m JOIN chat_anchors a ON a.message_id=m.id WHERE m.id=(SELECT MAX(id) FROM chat_messages) AND m.role='assistant'").fetchone()
        from patch_draft import decode_anchor
        try:return decode_anchor(json.loads(row[0])) if row else None
        except (ValueError,TypeError):return None
    def recent_web_sources(self):
        reset=self.db.execute("SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1").fetchone()[0]
        rows=self.db.execute("SELECT detail FROM chat_anchors WHERE message_id>? ORDER BY message_id DESC LIMIT 12",(reset,)).fetchall()
        found=[]
        for (detail,) in rows:
            try:
                a=json.loads(detail)
                if isinstance(a,dict) and a.get("kind")=="web" and isinstance(a.get("excerpts"),list):found.append(a)
            except (TypeError,ValueError):pass
        return found
    def saved_web_sources(self):
        reset=self.db.execute("SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1").fetchone()[0]
        rows=self.db.execute("SELECT a.detail FROM chat_anchors a JOIN chat_messages m ON a.message_id=m.id WHERE m.role='assistant' AND m.id>? ORDER BY m.id DESC LIMIT 40",(reset,)).fetchall()
        found=[]
        for (detail,) in rows:
            try:
                a=json.loads(detail)
                if isinstance(a,dict) and a.get("kind")=="web" and isinstance(a.get("excerpts"),list):found.append(a)
                elif isinstance(a,dict) and a.get("kind")=="research":found.extend(x for x in a.get("read_sources",[])[:3] if isinstance(x,dict) and x.get("kind")=="web")
            except (TypeError,ValueError):pass
        return found
    def grounded(self,text,anchor,explicit):
        query=explicit if explicit is not None else text
        prior=anchor.get("grounded_question","") if grounded_math.no_add_followup(query) and isinstance(anchor,dict) and anchor.get("kind")=="grounded" else ""
        sources=grounded_evidence.select_sources(self.recent_web_sources(),query,prior)
        if not sources:return self.result("Nie ma odpowiednich zapisanych fragmentów. Najpierw odczytaj publiczną stronę.")
        answer=grounded_math.answer(sources,query,prior)
        if answer is None:
            rows=["Nie potwierdziłem pełnej odpowiedzi automatycznie. Oto zapisane fragmenty źródeł:"]
            for source in sources:
                rows.append("["+source["id"]+"] "+" • ".join(source["excerpts"][:3]))
            answer="\n".join(rows)
        return self.result(grounded_evidence.safe_answer(answer,sources),anchor={"kind":"grounded","grounded_question":prior or query,"sources":[x["url"] for x in sources]})
    def project_key(self):
        return hashlib.sha256(str(self.s.w.root).encode()).hexdigest()
    def diagnosis_anchor(self,detail):
        if not isinstance(detail,dict) or not isinstance(detail.get("proposal"),str):return None
        p=self.s.w.pending.get(detail["proposal"])
        if not p or not p["old"]:return None
        return {"kind":"patch","project":self.project_key(),"path":p["path"],"old":p["old"],"new":hashlib.sha256(p["text"].encode()).hexdigest(),"proposal":detail["proposal"],"case":detail.get("arithmetic_case")}
    def exact_draft_available(self):
        # A single durable review slot; never replace a different saved or
        # active proposal merely because another supported tool can run.
        return not self.s.w.pending and not self.s.w.groups and not self.db.execute("SELECT 1 FROM chat_patch_draft LIMIT 1").fetchone()
    def exact_proposal_anchor(self,proposal,replacing=None):
        from patch_draft import EXACT_KEY,EXACT_FLAG,exact_pending,exact_source
        a=self.diagnosis_anchor(proposal)
        if a is None:return None
        w=self.s.w;p=w.pending.get(a["proposal"]);saved=self.drafts.load()
        if w.groups or set(w.pending)!={a["proposal"]} or (saved is not None and (saved[0].get("proposal")!=replacing or EXACT_KEY not in saved[0])):return None
        if not isinstance(p,dict) or not isinstance(p.get("exact_old"),str):return None
        a[EXACT_KEY]=p["exact_old"]
        try:
            if not exact_pending(a,p,unmarked=True) or not exact_source(w,a):return None
            p[EXACT_FLAG]=True
            return a
        except (OSError,ValueError,TypeError,UnicodeError,KeyError):return None
    def exact_proposal_result(self,proposal,answer):
        a=self.exact_proposal_anchor(proposal)
        return self.result(answer if a else answer+" Nie potwierdziłem zapisu wersji roboczej na później.",anchor=a)
    def continue_patch(self,a,explain=False):
        if not isinstance(a,dict) or a.get("kind")!="patch" or a.get("project")!=self.project_key():
            return self.result("Którą poprawkę mam sprawdzić? Opisz problem lub podaj plik.")
        try:
            path=a["path"];source=self.s.w.read(path);current=hashlib.sha256(source.encode()).hexdigest()
            p=self.s.w.pending.get(a["proposal"])
            match=bool(p and p["path"]==path and p["old"]==a["old"] and hashlib.sha256(p["text"].encode()).hexdigest()==a["new"])
            from patch_draft import EXACT_KEY,exact_pending
            if EXACT_KEY in a:
                from project_audit052 import read_bytes
                actual=hashlib.sha256(read_bytes(self.s.w,path)).hexdigest()
                if actual==a["new"]:state="saved"
                elif actual!=a[EXACT_KEY]:state="changed"
                elif self.s.w.groups or set(self.s.w.pending)-{a["proposal"]}:
                    return self.result("Nie potwierdziłem jednej bieżącej wersji roboczej. Najpierw rozstrzygnij pozostałe propozycje.")
                elif p is not None and not exact_pending(a,p):
                    return self.result("Poprzednia propozycja nie odpowiada zapisanej wersji. Niczego nie zmieniłem.")
                else:state="pending" if exact_pending(a,p) else "missing"
            else:state=followup.patch_status(a["old"],a["new"],current,match)
        except (ValueError,OSError,KeyError,TypeError):
            return self.result("Poprzedni plik jest niedostępny. Wybierz właściwy folder i opisz problem.")
        if state=="changed":return self.result("Plik "+path+" zmienił się od diagnozy. Opisz aktualny problem, żebym nie poprawiał nieaktualnego kodu.")
        if state=="missing":
            if self.drafts.restore(a,self.s.w,self.project_key()):
                p=self.s.w.pending[a["proposal"]];state="pending"
            else:return self.result("Zmiana w "+path+" nie została zapisana, a poprzedniej propozycji już nie ma. Opisz ponownie problem.")
        target=source if state=="saved" else p["text"]
        proof="";case=a.get("case")
        if case and case.get("kind")!="cup":
            from safe_math_check import verify_patch
            try:passed=verify_patch(target,case)
            except (ValueError,TypeError,KeyError):passed=False
            if not passed:return self.result("Nie potwierdziłem poprzedniego testu dla "+path+". Nie zapisuję nic.")
            proof=" Poprzedni przykład arytmetyczny przechodzi."
        elif case:proof=" Treść odpowiada poprawce, której test przeszedł wcześniej."
        answer=("Sprawdziłem "+path+". Zawiera dokładnie wcześniej przygotowaną wersję poprawki." if state=="saved" else "Sprawdziłem "+path+". Poprawka czeka pod rozmową na zapis.")
        detail=""
        if explain and state=="pending":
            import difflib
            diff="".join(difflib.unified_diff(source.splitlines(True),target.splitlines(True),fromfile="przed",tofile="po"))
            detail="\n"+diff if len(diff)<=1200 else " Zobacz szczegóły poprawki pod rozmową."
        return self.result(answer+proof+" Nie uruchamiałem projektu."+detail,anchor=a)
    def direct_code_result(self,text):
        before=set(self.s.w.pending)
        answer=self.s.agent.run(text)
        created=set(self.s.w.pending)-before
        if len(created)==1 and not self.s.w.groups:
            key=next(iter(created));anchor=self.diagnosis_anchor({"proposal":key})
            if anchor:
                answer="Przygotowałem poprawkę w "+anchor["path"]+". Zatwierdź ją po przeglądzie. Nie zapisałem pliku. Możesz do niej wrócić po ponownym uruchomieniu."
                return self.result(answer,anchor=anchor)
        return self.result(answer)
    @staticmethod
    def diagnostic_route070(tool,text):
        return tool=="diagnosis" or (tool=="programming" and not named_file(text) and re.search(r"\b(napraw|popraw|zmien|sprawdz|przeanalizuj)\b",folded(text)))
    def diagnostic_failure070(self,text,error=None):
        import conversation_failure070 as failure
        import diagnosis_fallback065 as fallback
        if isinstance(error,failure.TextResponseInvalid):
            answer=failure.INVALID+" Nie przygotowałem poprawki ani nie zapisałem plików."
        else:answer=fallback.run(self,text)
        return self.result(answer,anchor={"kind":"interrupted_generation"})
    def diagnostic_attempt070(self,text):
        # Catch only transport/response failures explicitly classified by the
        # model adapter. Preserve unrelated project/test/validation errors.
        from conversation_failure070 import TextEngineUnavailable,TextResponseInvalid
        try:return diagnose(self.s.agent,text),None
        except (TextEngineUnavailable,TextResponseInvalid) as exc:return None,self.diagnostic_failure070(text,exc)
    def code_task(self,tool,text):
        if self.diagnostic_route070(tool,text):
            r,failure=self.diagnostic_attempt070(text)
            if failure is not None:return failure
            answer,detail=r
            shown=answer
            if detail and "pokaz popraw" in folded(text):
                p=self.s.w.pending.get(detail["proposal"]);old=self.s.w.read(p["path"]) if p else ""
                if p:
                    import difflib
                    diff="".join(difflib.unified_diff(old.splitlines(True),p["text"].splitlines(True),fromfile="przed",tofile="po"))
                    if len(diff)<=1200:shown+="\n"+diff
            return self.result(shown,diagnosis=detail,diagnosis_details=answer,anchor=self.diagnosis_anchor(detail))
        return self.direct_code_result(text)
    def temporary_code(self,tool,text,progress):
        agent=self.s.agent;manager=agent.model
        network,repo=agent.network,agent.repo_session
        if progress:progress("Przełączam lokalny model tylko na czas programowania…")
        entered=False
        try:
            with manager.coding() as coder:
                entered=True
                if progress and getattr(manager,"active",None) is not None and manager.active.name=="qwen-coder-3b.gguf":
                    progress("Używam zainstalowanego lekkiego Qwen Coder 3B tylko do tego zadania (profil testowy).")
                agent.model=coder;agent.network=False;agent.repo_session=None
                return self.code_task(tool,text)
        except (ValueError,OSError) as exc:
            import diagnosis_fallback065 as fallback
            if not entered and fallback.eligible(tool,text):return self.result(fallback.run(self,text))
            return self.result("Nie wykonano zadania: "+str(exc)[:400])
        finally:
            agent.model=manager;agent.network=network;agent.repo_session=repo
            if progress:progress(manager.warning or "Przywrócono profil rozmowy.")
    def send(self,text,progress=None,preview=None):
        if not isinstance(text,str) or not text.strip() or len(text)>8000:raise ValueError("Wpisz polecenie (maks. 8000 znaków).")
        import conversation_failure070,turn_frame_gui070,unfulfilled_goal073
        frame_enabled=turn_frame_gui070.enabled(self.s)
        if frame_enabled:
            draft=public_demo_text(text.strip())
            if conversation_failure070.boundary(self)=="orphan":
                recovered=conversation_failure070.recover_verified_orphan(self,draft,progress)
                if recovered is not None:
                    # An actual accepted recovery is a new committed turn.
                    import program_pilot_gui070,public_pilot_gui070
                    program_pilot_gui070.revoke(self,False)
                    public_pilot_gui070.before_legacy_turn(self.s,False)
                    turn_frame_gui070.invalidate(self)
                    pilot=getattr(self,"_read_pilot070",None)
                    if pilot is not None:pilot.before_legacy_turn()
                    elif self.db.execute("SELECT 1 FROM chat_options WHERE name='local_goal_pilot_active070_HOLD'").fetchone():
                        with self.db:self.db.execute("DELETE FROM chat_options WHERE name='local_goal_pilot_active070_HOLD'")
                    return recovered
            response=None if unfulfilled_goal073.candidate(self.last_anchor(),draft) else turn_frame_gui070.maybe_offer(self,draft)
            if response is not None:return response
        if getattr(self,"_public_ui070",None) is not None or self.db.execute("SELECT 1 FROM chat_options WHERE name IN ('public_capture_scope070_HOLD','public_capture_state070_HOLD') LIMIT 1").fetchone():
            import public_pilot_gui070
            public_pilot_gui070.before_legacy_turn(self.s,True)
        import program_pilot_gui070
        program_pilot_gui070.revoke(self,True)
        turn_frame_gui070.invalidate(self)
        pilot=getattr(self,"_read_pilot070",None)
        if pilot is not None:pilot.before_legacy_turn()
        elif self.db.execute("SELECT 1 FROM chat_options WHERE name='local_goal_pilot_active070_HOLD'").fetchone():
            # A legacy turn without the optional protected-key host revokes
            # old pilot activity; never restore a stale or unauthenticated goal.
            with self.db:self.db.execute("DELETE FROM chat_options WHERE name='local_goal_pilot_active070_HOLD'")
        text=public_demo_text(text.strip())
        interrupted=conversation_failure070.boundary(self)
        if interrupted=="orphan":
            if not frame_enabled:
                recovered=conversation_failure070.recover_verified_orphan(self,text,progress)
                if recovered is not None:return recovered
            # A process exit or unrelated failure left the earlier user turn
            # without a saved result. Do not invent its cause or replay it.
            self.result(conversation_failure070.ORPHAN,anchor={"kind":"interrupted_generation"})
        pending_history=unfulfilled_goal073.rows(self)
        retained=unfulfilled_goal073.resolve(pending_history,self.project_key(),text)
        if retained is not None:
            self.add("user",text)
            return self.result(retained[0],anchor=retained[1])
        if interrupted is not None and not unfulfilled_goal073.quoted_antecedent(self.last_anchor(),text) and conversation_failure070.unresolved_reference(text):
            # Do not bypass the ordinary sensitive-context guards by writing
            # raw credentials/private references into the interruption history.
            held=unfulfilled_goal073.review(pending_history,self.project_key(),text)
            self.add("user","[Pominięto prywatny zakres]" if personal_memory.sensitive(text) or project_read.scrub(text)!=text else text)
            if held is not None:return self.result(held[0],anchor=held[1])
            return self.result(conversation_failure070.UNBOUND,anchor={"kind":"interrupted_generation"})
        projected=self.history(context_only=True,_with_ids=True)
        immediate_prior=self.immediate_context_user(projected)
        previous=[{k:v for k,v in row.items() if k!="_context_id"} for row in projected];a=self.last_anchor()
        import research_refresh054
        refresh_batch=research_refresh054.batch_request(text)
        if refresh_batch is not None:
            self.add("user",text if refresh_batch else "Wybór źródeł do ponownego odczytu (nieprawidłowy zakres)")
            answer,kept=research_refresh054.run_batch(a,refresh_batch,progress=progress,preview=preview)
            return self.result(answer,anchor=kept)
        import docx_transfer069
        transfer_result=docx_transfer069.route(self,text,a)
        if transfer_result is not None:return transfer_result
        import native_compose_intent069
        compose_result=native_compose_intent069.route(self,text,a)
        if compose_result is not None:return compose_result
        import native_timer_intent069
        timer_result=native_timer_intent069.route(self,text,a)
        if timer_result is not None:return timer_result
        import native_calc_intent069
        calc_result=native_calc_intent069.route(self,text,a)
        if calc_result is not None:return calc_result
        import native_form_intent069
        form_result=native_form_intent069.route(self,text,a)
        if form_result is not None:return form_result
        import program_handoff071
        handoff=program_handoff071.route(self,text,a)
        if handoff is not None:return handoff
        import app_intent069
        app_result=app_intent069.route(self,text,a)
        if app_result is not None:return app_result
        import wav_trim_follow068
        wav_receipt=wav_trim_follow068.recover(self,text,a)
        if wav_receipt is not None:return wav_receipt
        import derived_follow068
        follow_result=derived_follow068.handle(self,text,a,progress)
        if follow_result is not None:return follow_result
        import derived_goal068
        derived_result=derived_goal068.handle(self,text,a,progress)
        if derived_result is not None:return derived_result
        import composite_key069
        composite_key=composite_key069.request(text)
        if composite_key is not None:
            self.add("user","Wymaganie klucza CSV" if composite_key[0]=="bad" else text)
            return self.result(composite_key069.handle(self,composite_key),anchor={"kind":"project_read","project":self.project_key()})
        import json_requirements069
        json_requirement=json_requirements069.request(text)
        if json_requirement is not None:
            self.add("user","Wymaganie JSON" if json_requirement[0]=="bad" else text)
            return self.result(json_requirements069.handle(self,json_requirement),anchor={"kind":"project_read","project":self.project_key()})
        import natural_chart069
        chart_result=natural_chart069.route(self,text,a)
        if chart_result is not None:return chart_result
        import model_budget069
        model_budget=model_budget069.request(text)
        if model_budget is not None:
            self.add("user",text)
            return self.result(model_budget069.handle(self,model_budget),anchor={"kind":"project_read","project":self.project_key()})
        import file_choice_memory069
        learned_choice=file_choice_memory069.request(text)
        if learned_choice is not None:
            self.add("user",text)
            return file_choice_memory069.handle(self,a,learned_choice)
        import import_policy069
        import_policy=import_policy069.request(text)
        if import_policy is not None:
            self.add("user",text)
            return self.result(import_policy069.handle(self,import_policy),anchor={"kind":"project_read","project":self.project_key()})
        import local_bundle069
        bundle_result=local_bundle069.route(self,text,a)
        if bundle_result is not None:return bundle_result
        import goal_flow068
        goal_result=goal_flow068.request(self,text,a,progress)
        if goal_result is not None:return goal_result
        import intent_scope069
        learned_scope=intent_scope069.confirm(self,text,a)
        if learned_scope is not None:return learned_scope
        import intent_slot069
        learned_slot=intent_slot069.confirm(self,text,a)
        if learned_slot is not None:return learned_slot
        import writing_revision066
        revision=writing_revision066.request(text)
        if revision is not None and writing_revision066.eligible(a) and not natural_chat.writing_followup(text,a):
            return writing_revision066.handle(self,text,revision,a)
        import web_capability066 as webcap
        webcap_cmd=webcap.request(text)
        if webcap_cmd and (webcap_cmd!="dissent" or webcap.relevant(self,a)):
            return webcap.handle(self,text,webcap_cmd,a)
        import read_correction066
        correction=read_correction066.request(text)
        if correction is not None:
            prior_read=read_correction066.previous(self,a)
            if prior_read:return read_correction066.handle(self,text,correction,prior_read)
            if isinstance(a,dict) and a.get("kind") in ("project_read","artifact_intent065","read_correction066"):
                self.add("user",text);return self.result(read_correction066.MISSING)
        import model_context_metrics066 as model_metrics
        metric_cmd=model_metrics.request(text)
        if metric_cmd:
            source=model_metrics.previous(self,a)
            if source or (isinstance(a,dict) and a.get("kind") in model_metrics.KINDS) or model_metrics.explicit(text):
                return model_metrics.handle(self,text,metric_cmd,a,source)
        import review_propose066
        review_path=review_propose066.request(text)
        if review_path is not None:return review_propose066.handle(self,text,review_path)
        import source_rejection069
        exclusion=source_rejection069.request(text)
        if exclusion is not None:
            self.add("user",text)
            return source_rejection069.handle(self,exclusion,a,progress,preview)
        import source_memory067
        source_memory=source_memory067.request(text)
        if source_memory is not None:
            self.add("user","Zapamiętane publiczne źródła")
            if source_memory[0]=="refresh" and progress:progress("Sprawdzam ponownie zapamiętane źródło…")
            return self.result(source_memory067.handle(self,source_memory,a),anchor={"kind":"local_chat_history"})
        import plan_step067
        replay_step=plan_step067.request(text)
        if replay_step is not None:return plan_step067.handle(self,text,replay_step,a)
        import natural_read_plan066
        read_plan=natural_read_plan066.request(text)
        if read_plan is not None:
            return natural_read_plan066.handle(self,text,read_plan)
        import creative_choice066
        asset_choice066=creative_choice066.requested(text,a)
        if asset_choice066 is not None:
            return creative_choice066.handle(self,text,asset_choice066,a)
        import task_status067
        if task_status067.request(text):return task_status067.handle(self,text,a)
        import pending_control066
        pending_control=pending_control066.request(text)
        if pending_control is not None:
            return pending_control066.handle(self,text,pending_control,a)
        import review_checks068
        import pending_contract065
        if review_checks068.natural_request(text) and not pending_contract065.request(text) and self.s.w.pending and not self.s.w.groups:
            report=review_checks068.run(self)
            if report is None:
                import project_patch_tests065
                report=project_patch_tests065.run(self)
            self.add("user",text);return self.result(report)
        import polite_read066
        read_text,hold_read=polite_read066.normalize(text)
        if hold_read:
            self.add("user",text)
            return self.result(polite_read066.HOLD)
        creative_kind066=explicit_creative(text)
        if creative_kind066 in ("creative_hold","creative_multi"):
            import creative_request066
            if photo_chat059.sensitive(text):return self.result(photo_chat059.PRIVATE)
            self.add("user",text)
            clarification066=creative_choice066.prepare(text) if creative_kind066=="creative_multi" else None
            if clarification066 is not None:return self.result(clarification066[0],anchor=clarification066[1])
            return self.result(creative_request066.HOLD if creative_kind066=="creative_hold" else creative_request066.MULTI)
        if creative_kind066 in ("image","image_real") and photo_chat059.sensitive(text):
            return self.result(photo_chat059.PRIVATE)
        import axial_bore068
        axial_bore=axial_bore068.request(text)
        if axial_bore is not None:
            return axial_bore068.handle(self,axial_bore)
        import radial_goal068
        radial_goal=radial_goal068.request(text)
        if radial_goal is not None:
            return radial_goal068.handle(self,radial_goal)
        import photo_denoise068
        photo_denoise=photo_denoise068.request(text)
        if photo_denoise is not None:
            return photo_denoise068.handle(self,photo_denoise)
        import white_balance068
        white_balance=white_balance068.request(text)
        if white_balance is not None:
            return white_balance068.handle(self,white_balance)
        import texture_light068
        texture_light=texture_light068.request(text)
        if texture_light is not None:
            return texture_light068.handle(self,texture_light)
        import multi_outline068
        multi_outline=multi_outline068.request(text)
        if multi_outline is not None:
            return multi_outline068.handle(self,multi_outline)
        import mesh_pivot068
        pivot=mesh_pivot068.request(text)
        if pivot is not None:
            return mesh_pivot068.handle(self,pivot)
        import world_pbr068
        world_pbr=world_pbr068.request(text)
        if world_pbr is not None:
            return world_pbr068.handle(self,world_pbr)
        import constraint_scene069
        constraint_scene=constraint_scene069.request(text)
        if constraint_scene is not None:
            return constraint_scene069.handle(self,text,constraint_scene)
        import scene_host_compiler068
        scene_goal=scene_host_compiler068.request(text)
        if scene_goal is not None:
            return scene_host_compiler068.handle(self,text,scene_goal)
        import parametric_revision069
        parametric_revision=parametric_revision069.request(text,a)
        if parametric_revision is not None:
            return parametric_revision069.handle(self,text,parametric_revision,a)
        import perforated_panel069
        perforated_panel=perforated_panel069.request(text)
        if perforated_panel is not None:
            return perforated_panel069.handle(self,text,perforated_panel)
        import hollow_loft069
        hollow_loft=hollow_loft069.request(text)
        if hollow_loft is not None:
            return hollow_loft069.handle(self,text,hollow_loft)
        import rounded_box069
        rounded_box=rounded_box069.request(text)
        if rounded_box is not None:
            return rounded_box069.handle(self,text,rounded_box)
        import helix_ribbon069
        helix_ribbon=helix_ribbon069.request(text)
        if helix_ribbon is not None:
            return helix_ribbon069.handle(self,text,helix_ribbon)
        import elbow_curve069
        elbow_curve=elbow_curve069.request(text)
        if elbow_curve is not None:
            return elbow_curve069.handle(self,text,elbow_curve)
        import arch_curve069
        arch_curve=arch_curve069.request(text)
        if arch_curve is not None:
            return arch_curve069.handle(self,text,arch_curve)
        import cut_model069
        cut_model=cut_model069.request(text)
        if cut_model is not None:
            return cut_model069.handle(self,text,cut_model,a)
        import union_model069
        if union_model069.request(text):
            return union_model069.handle(self,text,a)
        import arrange_group069
        arrange_group=arrange_group069.request(text)
        if arrange_group is not None:
            return arrange_group069.handle(self,text,arrange_group,a)
        import remove_branch069
        remove_branch=remove_branch069.request(text)
        if remove_branch is not None:
            return remove_branch069.handle(self,text,remove_branch,a)
        import symmetry069
        symmetry=symmetry069.request(text)
        if symmetry is not None:
            return symmetry069.handle(self,text,symmetry,a)
        import append_part069
        append_part=append_part069.request(text)
        if append_part is not None:
            return append_part069.handle(self,text,append_part,a)
        import part_material069
        part_material=part_material069.request(text)
        if part_material is not None:
            return part_material069.handle(self,text,part_material,a)
        import model_material067
        material_model= model_material067.request(text)
        if material_model is not None:
            if not model_material067.owns_failed_creation(text,material_model):
                self.add("user",text)
                return self.result(unfulfilled_goal073.NOTICE,anchor=unfulfilled_goal073.mark(self.project_key(),text))
            return model_material067.handle(self,text,material_model,a)
        import table_xlsx069
        xlsx_mode=table_xlsx069.request(text)
        if xlsx_mode is not None:return table_xlsx069.handle(self,text,xlsx_mode,a)
        import chat_table065
        table_command=chat_table065.request(text)
        if table_command is not None:
            return chat_table065.handle(self,text,table_command,a)
        import chat_calculator065
        calculation=chat_calculator065.request(read_text,a)
        if calculation is not None:
            return chat_calculator065.handle(self,text,calculation,a)
        import topic_recall065
        topic_reference=topic_recall065.request(text,a)
        if topic_reference is not None:
            return topic_recall065.handle(self,text,topic_reference,a)
        import text_extract065
        extraction=text_extract065.request(text)
        if extraction is not None:
            return text_extract065.handle(self,text,extraction,a)
        import draft_print069
        print_title=draft_print069.request(text)
        if print_title is not None:return draft_print069.handle(self,text,print_title,a)
        import text_versions067
        draft_versions=text_versions067.request(text)
        if draft_versions is not None:return text_versions067.handle(self,text,draft_versions,a)
        import text_workshop065
        draft_command=text_workshop065.request(text)
        if draft_command is not None:
            return text_workshop065.handle(self,text,draft_command,a)
        import result_scope065
        if result_scope065.request(text):
            return result_scope065.handle(self,text,a)
        import lod_job067
        lod=lod_job067.request(text)
        if lod is not None:
            self.add("user",text)
            return lod_job067.handle(self,lod)
        import scene_render066
        scene_job=scene_render066.request(text)
        if scene_job is not None:
            self.add("user",text)
            return scene_render066.handle(self,scene_job)
        import file_health067
        health_cmd=file_health067.request(text,a,self.project_key())
        if health_cmd is not None:return file_health067.handle(self,text,health_cmd,a)
        import artifact_intent065
        natural_artifact=artifact_intent065.choice(text,a,self.project_key()) or artifact_intent065.request(read_text)
        if natural_artifact is not None:
            return artifact_intent065.run(self,text,natural_artifact)
        import measurement_follow067
        measurement_follow=measurement_follow067.request(text)
        if measurement_follow is not None:
            measurement_prior=measurement_follow067.previous(self,a)
            if measurement_prior is not None:
                return measurement_follow067.handle(self,text,measurement_follow,measurement_prior)
            if measurement_follow[1]:
                if measurement_follow[0] and measurement_follow067.legacy_context(self,a):
                    import readonly_follow065
                    return readonly_follow065.handle(self,text,("file",measurement_follow[0]),a)
                return measurement_follow067.handle(self,text,measurement_follow,None)
        import readonly_follow065
        follow_readonly=readonly_follow065.request(text)
        if follow_readonly is not None:
            return readonly_follow065.handle(self,text,follow_readonly,a)
        import learn_routine067
        learn_plan=learn_routine067.request(text)
        if learn_plan is not None:return learn_routine067.handle(self,text,learn_plan,a)
        import readonly_batch065
        batch=readonly_batch065.request(text)
        if batch is not None:
            return readonly_batch065.handle(self,text,batch)
        import read_resume067
        resume_read=read_resume067.request(text)
        if resume_read is not None:return read_resume067.handle(self,text,resume_read,a)
        import conversation_switch065
        resume_context=conversation_switch065.request(text)
        if resume_context is not None:
            return conversation_switch065.handle(self,text,resume_context)
        import local_app_revision064
        revision=local_app_revision064.request(text)
        if revision is not None:
            self.add("user",text)
            return local_app_revision064.handle(self,a,revision)
        import local_app_preview064
        if local_app_preview064.request(text):
            self.add("user",text)
            return local_app_preview064.handle(self,a)
        import form_app064
        form=form_app064.request(text)
        if form is not None:
            self.add("user",text)
            return form_app064.handle(self,form)
        import calculator_app064
        calc=calculator_app064.request(text)
        if calc is not None:
            self.add("user",text)
            return calculator_app064.handle(self,calc)
        import model_scene_budget064,project_model_save064
        model_budget=model_scene_budget064.request(text)
        if model_budget is not None:
            archive=project_model_save064.latest(self)
            self.add("user",text)
            return model_scene_budget064.handle(self,model_budget,archive)
        model_save=project_model_save064.request(text)
        if model_save is not None:
            archive=project_model_save064.latest(self)
            self.add("user",text)
            return project_model_save064.handle(self,model_save,archive)
        import composition_model066
        composition=composition_model066.request(text)
        if composition is not None:
            self.add("user",text)
            return composition_model066.handle(self,composition)
        import relational_model065
        relative_layout=relational_model065.request(text)
        if relative_layout is not None:
            self.add("user",text)
            return relational_model065.handle(self,relative_layout)
        import natural_model064
        model_description=natural_model064.request(text)
        if model_description is not None:
            self.add("user",text)
            return natural_model064.handle(self,model_description,a)
        import footprint069
        footprint=footprint069.request(text)
        if footprint is not None:
            return footprint069.handle(self,text,footprint,a)
        import lift_support069
        lift_support=lift_support069.request(text)
        if lift_support is not None:
            return lift_support069.handle(self,text,lift_support,a)
        import part_edit067
        part_edit=part_edit067.request(text)
        if part_edit is not None:
            return part_edit067.handle(self,text,part_edit,a)
        import solid_boolean067
        boolean_shape=solid_boolean067.request(text)
        if boolean_shape is not None:
            self.add("user",text)
            return solid_boolean067.handle(self,boolean_shape)
        import natural_composition066
        prose_parts=natural_composition066.request(text)
        if prose_parts is not None:
            self.add("user",text)
            return natural_composition066.handle(self,prose_parts)
        import triage_repair064
        if triage_repair064.request(text,a):
            self.add("user",text)
            return triage_repair064.handle(self,a)
        import godot_frame_work064
        if godot_frame_work064.request(text):
            self.add("user",text)
            try:answer=godot_frame_work064.run(self.s.w)
            except (ValueError,OSError,TypeError):answer=godot_frame_work064.HOLD
            return self.result(answer,anchor={"kind":"project_read","scope":"frame_work064","project":self.project_key()} if not answer.startswith(godot_frame_work064.HOLD) else None)
        import startup_triage064
        triage=startup_triage064.request(text,a)
        if triage:
            self.add("user",text)
            return startup_triage064.handle(self,triage,a)
        import godot_performance059
        perf=godot_performance059.request(text,a)
        if perf is not None:
            self.add("user",text)
            answer,evidence=godot_performance059.run(self,perf,a)
            return self.result(answer,anchor=evidence)
        import project_diagnose065
        if project_diagnose065.request(text):
            self.add("user","[Pominięto prywatny zakres]" if personal_memory.sensitive(text) or project_read.scrub(text)!=text else text)
            return self.result(project_diagnose065.run(self,text),anchor={"kind":"project_read","project":self.project_key()})
        import diagnosis_evidence065
        suspect_query=diagnosis_evidence065.request(text)
        if suspect_query is not None:
            self.add("user",text)
            return self.result(diagnosis_evidence065.run(self,suspect_query))
        import trace_keyword_repair067
        trace_keyword=trace_keyword_repair067.request(text)
        if trace_keyword is not None:
            self.add("user",trace_keyword_repair067.LABEL)
            return self.result(trace_keyword_repair067.handle(self,trace_keyword))
        import trace_attribute_repair067
        trace_attribute=trace_attribute_repair067.request(text)
        if trace_attribute is not None:
            self.add("user",trace_attribute_repair067.LABEL)
            return self.result(trace_attribute_repair067.handle(self,trace_attribute))
        import trace_file_repair067
        trace_file=trace_file_repair067.request(text)
        if trace_file is not None:
            self.add("user",trace_file_repair067.LABEL)
            return self.result(trace_file_repair067.handle(self,trace_file))
        import trace_name_repair066
        trace_name=trace_name_repair066.request(text)
        if trace_name is not None:
            self.add("user",trace_name_repair066.LABEL)
            return self.result(trace_name_repair066.handle(self,trace_name))
        import pasted_trace065
        pasted=pasted_trace065.request(text)
        if pasted is not None:
            self.add("user",pasted_trace065.LABEL)
            return self.result(pasted_trace065.run(self,pasted))
        import trace_reference059
        trace_ref=trace_reference059.request(text)
        if trace_ref is not None:
            self.add("user",text if trace_ref[0]!="invalid" else "Wyjaśnienie błędu z raportu")
            answer,evidence=trace_reference059.run(self,trace_ref,a,progress,preview)
            return self.result(answer,anchor=evidence)
        import project_example_repair065
        if project_example_repair065.request(text):
            self.add("user",text)
            return self.result(project_example_repair065.run(self))
        import example_repair059
        import symptom_repair066
        natural_reply=symptom_repair066.reply_value(text,a)
        if natural_reply is not None:
            self.add("user",text)
            answer,evidence=symptom_repair066.feedback(self,a,natural_reply)
            return self.result(answer,anchor=evidence)
        reply=example_repair059.answer_request(text)
        if reply is not None:
            self.add("user",text)
            detail={"kind":"project_read","project":self.project_key()}
            return self.result(example_repair059.resolve(self,a,reply,detail),anchor=detail)
        repair_file=example_repair059.request(text)
        if repair_file is not None:
            self.add("user",text if repair_file else "Dopasowanie wzoru do przykładów")
            detail={"kind":"project_read","project":self.project_key()}
            answer=example_repair059.run(self,repair_file,detail)
            return self.result(answer,anchor=detail)
        import project_regression059
        if project_regression059.request(text):
            self.add("user",text)
            return self.result(project_regression059.run(self),
                               anchor={"kind":"project_read","project":self.project_key()})
        import startup_impact063
        if startup_impact063.request(text):
            self.add("user",text)
            return self.result(startup_impact063.handle(self),anchor={"kind":"local_chat_history"})
        import project_decisions064
        decision=project_decisions064.request(text)
        if decision is not None:
            self.add("user","Zapisz ustalenie projektu" if decision[0]=="save" else text)
            return self.result(project_decisions064.handle(self,decision),anchor={"kind":"local_chat_history"})
        import project_checkpoint062
        checkpoint=project_checkpoint062.request(text)
        if checkpoint is not None:
            self.add("user",text)
            return self.result(project_checkpoint062.handle(self,checkpoint),anchor={"kind":"local_chat_history"})
        import project_tasks062
        task_command=project_tasks062.request(text)
        if task_command is not None:
            self.add("user","Dodaj zadanie do projektu" if task_command[0]=="add" else text)
            return self.result(project_tasks062.handle(self,task_command),anchor={"kind":"local_chat_history"})
        import csv_learning063
        csv_learn=csv_learning063.request(text)
        if csv_learn is not None:
            self.add("user",text)
            return self.result(csv_learning063.handle(self,csv_learn),anchor={"kind":"project_read","project":self.project_key()})
        import requirements_transfer069
        inherited_requirements=requirements_transfer069.request(text)
        if inherited_requirements is not None:
            self.add("user",text)
            return self.result(requirements_transfer069.handle(self,inherited_requirements),anchor={"kind":"project_read","project":self.project_key()})
        import copy_tests067
        inherited_tests=copy_tests067.request(text)
        if inherited_tests is not None:
            self.add("user",text)
            return self.result(copy_tests067.handle(self,inherited_tests),anchor={"kind":"project_read","project":self.project_key()})
        import example_memory059
        import helper_composition066
        composed=helper_composition066.request(text)
        if composed is not None:
            self.add("user",text)
            return self.result(helper_composition066.command(self,composed),anchor={"kind":"project_read","project":self.project_key()})
        import branch_coverage069
        coverage=branch_coverage069.request(text)
        if coverage is not None:
            self.add("user",text);answer,detail=branch_coverage069.handle(self,a,coverage)
            return self.result(answer,anchor=detail)
        import example_feedback069
        correction=example_feedback069.request(text)
        if correction is not None:
            self.add("user",text);answer,detail=example_feedback069.handle(self,a,correction)
            return self.result(answer,anchor=detail)
        saved_examples=example_memory059.request(text)
        if saved_examples:
            label={"help":"Polecenie testów funkcji","change_help":"Zmiana wyniku testu"}
            self.add("user",label.get(saved_examples[0],text))
            detail={"kind":"project_read","project":self.project_key()}
            answer=example_memory059.handle(self,saved_examples,detail)
            return self.result(answer,anchor=detail)
        import project_vocabulary065
        vocabulary=project_vocabulary065.request(text)
        if vocabulary is not None:
            self.add("user",text)
            answer,detail=project_vocabulary065.handle(self,vocabulary)
            return self.result(answer,anchor=detail or {"kind":"project_read","project":self.project_key()})
        import intent_health067
        health_audit=intent_health067.request(text)
        if health_audit is not None:
            self.add("user",text)
            return self.result(intent_health067.handle(self,health_audit),anchor={"kind":"local_chat_history"})
        import read_feedback067
        feedback_choice=read_feedback067.request(text)
        if feedback_choice is not None:
            prior_feedback=read_feedback067.before(self,feedback_choice,a)
            self.add("user","Wybory zapamiętanych odczytów")
            return self.result(read_feedback067.handle(self,feedback_choice,prior_feedback),anchor={"kind":"local_chat_history"})
        import intent_retrieve066
        intent_retrieval=intent_retrieve066.request(text)
        if intent_retrieval is not None:
            self.add("user","Podobne zapamiętane odczyty projektu")
            answer,detail=intent_retrieve066.handle(self,intent_retrieval,a)
            return self.result(answer,anchor=detail or {"kind":"local_chat_history"})
        import portable_lessons066,portable_routines067
        routine_pack=portable_routines067.request(text)
        if routine_pack is not None:
            self.add("user","Przenoszenie zapamiętanych rutyn projektu")
            return self.result(portable_lessons066.handle(self,routine_pack,portable_routines067),anchor={"kind":"local_chat_history"})
        portable=portable_lessons066.request(text)
        if portable is not None:
            self.add("user","Przenoszenie zapamiętanych odczytów projektu")
            return self.result(portable_lessons066.handle(self,portable),anchor={"kind":"local_chat_history"})
        import intent_corrections066
        intent_correction=intent_corrections066.request(text)
        if intent_correction is not None:
            intent_correction,expected_read=intent_corrections066.resolve_last(self,intent_correction,a)
            self.add("user","Poprawka intencji projektu" if intent_correction[0] in ("save","replace","bad","last","transfer") else text)
            return self.result(intent_corrections066.handle(self,intent_correction,expected_read),anchor={"kind":"local_chat_history"})
        import counterexample069
        counterexample=counterexample069.request(text)
        if counterexample is not None:
            self.add("user",text)
            return self.result(counterexample069.handle(self,counterexample),anchor={"kind":"local_chat_history"})
        import negative_lesson065
        negative=negative_lesson065.request(text)
        if negative is not None:
            self.add("user",text)
            return self.result(negative_lesson065.handle(self,negative),anchor={"kind":"local_chat_history"})
        import routine_baseline065
        baseline=routine_baseline065.request(text)
        if baseline is not None:
            self.add("user",text)
            return self.result(routine_baseline065.handle(self,baseline),anchor={"kind":"local_chat_history"})
        import project_routines065
        routine=project_routines065.request(text)
        if routine is not None:
            self.add("user","Zapisz lokalną rutynę projektu" if routine[0] in ("save","replace") else text)
            return self.result(project_routines065.handle(self,routine),anchor={"kind":"local_chat_history"})
        import learning_audit068
        learning_audit=learning_audit068.request(text)
        if learning_audit is not None:
            self.add("user",text)
            return self.result(learning_audit068.run(self,learning_audit),anchor={"kind":"local_chat_history"})
        import tool_selfcheck065
        if tool_selfcheck065.request(text):
            self.add("user",text)
            return self.result(tool_selfcheck065.run(),anchor={"kind":"local_chat_history"})
        import intent_audit066
        audit_request=intent_audit066.request(text)
        if audit_request is not None:
            self.add("user","Oceń typ zadania")
            return self.result(intent_audit066.report(audit_request),anchor={"kind":"local_chat_history"})
        import intent_benchmark066
        intent_benchmark=intent_benchmark066.request(text)
        if intent_benchmark is not None:
            self.add("user",text)
            return self.result(intent_benchmark066.run(self,intent_benchmark),anchor={"kind":"local_chat_history"})
        import functional_model067
        function_test=functional_model067.request(text)
        if function_test is not None:
            self.add("user",text)
            return self.result(functional_model067.run(self,function_test),anchor={"kind":"local_chat_history"})
        import model_evaluation065
        evaluation=model_evaluation065.request(text)
        if evaluation is not None:
            self.add("user",text)
            return self.result(model_evaluation065.run(self,evaluation),anchor={"kind":"local_chat_history"})
        import repair_transfer067
        repair_transfer=repair_transfer067.request(text)
        if repair_transfer is not None:
            self.add("user",text)
            return self.result(repair_transfer067.handle(self,repair_transfer),anchor={"kind":"local_chat_history"})
        import repair_lesson065
        lesson=repair_lesson065.request(text)
        if lesson is not None:
            self.add("user",text)
            answer=repair_lesson065.handle(self,lesson)
            return self.result(answer,anchor={"kind":"local_chat_history"})
        import learn_patch061
        if learn_patch061.requested(text):
            self.add("user",text)
            return self.result(learn_patch061.run(self.s),anchor={"kind":"local_chat_history"})
        follow,requested_size=followup.request(text)
        memory_command=personal_memory.command(text)
        if memory_command and personal_memory.command_sensitive(memory_command):
            return self.result("Nie zapisuję haseł, tokenów ani poufnych numerów w pamięci rozmowy.")
        import research_trace068
        trace068=research_trace068.handle(self,text,a)
        if trace068 is not None:return trace068
        import dialogue059
        prior_answer=previous[-1]["content"] if previous and previous[-1].get("role")=="assistant" else ""
        explanation=dialogue059.clarify_template(text,prior_answer)
        if explanation is not None:
            self.add("user",text)
            return self.result(explanation)
        clarify_local=dialogue059.clarification(text,prior_answer)
        turn = dialogue059.reply(self, text, a)
        if turn is not None:
            return turn
        import ram_live061
        if ram_live061.requested(text):
            self.add("user",text)
            return self.result(ram_live061.handle(self.s.agent.model))
        import research_price_total064
        price_months=research_price_total064.request(text)
        if price_months is not None:
            self.add("user",text)
            return self.result(research_price_total064.answer(a,price_months),anchor=a if isinstance(a,dict) and a.get("kind")=="research" else None)
        import research_device_fit064
        fit_req=research_device_fit064.request(text)
        if fit_req is not None:
            self.add("user",text)
            from model_profiles import available_windows_ram
            return self.result(research_device_fit064.answer(a,fit_req,available_windows_ram() if fit_req[0]=="live" else None),anchor=a if isinstance(a,dict) and a.get("kind")=="research" else None)
        import model_budget059
        budget=model_budget059.request(text)
        if budget is not None:
            self.add("user",text)
            return self.result(model_budget059.handle(self.s.agent.model,budget))
        import source_identity065
        if source_identity065.request(text):
            self.add("user",text)
            return self.result(source_identity065.answer(a),anchor=a if isinstance(a,dict) and a.get("kind")=="research" else None)
        import source_dates065
        dates065=source_dates065.request(text)
        if dates065 is not None:
            self.add("user",text)
            return self.result(source_dates065.answer(a,dates065),anchor=a if isinstance(a,dict) and a.get("kind") in ("web","research") else None)
        import research_audit059
        source_audit=research_audit059.request(text)
        if source_audit is not None:
            answer,kept=research_audit059.result(a,source_audit)
            self.add("user",source_audit.history())
            return self.result(answer,anchor=kept)
        import tool_catalog058
        category=tool_catalog058.request(text)
        if category is not None:
            self.add("user",text)
            return self.result(tool_catalog058.answer(category),anchor=tool_catalog058.anchor(category))
        import units058
        converted=units058.run(read_text)
        if converted is not None:
            self.add("user",text)
            return self.result(converted)
        import calendar058
        calculated=calendar058.run(read_text)
        if calculated is not None:
            self.add("user",text)
            return self.result(calculated)
        import local_tasks058
        task=local_tasks058.request(text)
        if task is not None:
            if task[0]=='add' and local_tasks058.bad_title(task[1]):return self.result("Podaj zwykły opis zadania (maks. 160 znaków, bez danych dostępowych).",anchor={"kind":"local_chat_history"})
            try:
                row=self.db.execute("SELECT value FROM chat_options WHERE name='local_tasks058'").fetchone()
                raw=row[0] if row else '{"next":1,"items":[]}'
                value,answer,changed=local_tasks058.apply(raw,task)
                if changed:
                    with self.db:self.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",("local_tasks058",value))
                self.add("user",text)
                return self.result(answer,anchor={"kind":"local_chat_history"})
            except (OSError,ValueError,TypeError,KeyError,sqlite3.Error):return self.result("Nie potwierdziłem lokalnego zapisu listy zadań.",anchor={"kind":"local_chat_history"})
        import conversation_export055
        if conversation_export055.requested(text):
            rows=[]
            for role,content,reset,detail in reversed(self.db.execute("SELECT m.role,m.content,m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id DESC LIMIT 40").fetchall()):
                try:kind=json.loads(detail).get("kind") if detail else None
                except (ValueError,TypeError,AttributeError):kind=None
                rows.append((role,content,reset,kind))
            report=conversation_export055.report(rows)
            self.add("user",text)
            if report is None:return self.result("Nie ma wiadomości w bieżącym kontekście do zapisania.")
            return self.result("Przygotowałem lokalny tekst rozmowy. Zapisz TXT poniżej; bez załączników, możliwe skrócenia i maskowanie danych dostępowych.",anchor={"kind":"conversation_export","report":report})
        self.add("user",text)
        if memory_command:return self.remember(*memory_command, prior=a)
        import personal_facts059
        fact = personal_facts059.question(text)
        direct = None
        if fact is not None:
            direct = personal_facts059.answer(personal_memory.stored(self._memory_raw()), fact)
        elif personal_facts059.marked(a) and personal_facts059.source_request(text):
            direct = personal_facts059.source(self._memory_raw(), personal_facts059.previous(self.db))
        if direct:
            return self.result(direct, anchor={"kind": "local_chat_history", "personal_fact": True})
        import research_resume054
        if research_resume054.requested(text):
            answer,kept=research_resume054.latest(self.db,research_resume054.confirmed_only(text))
            return self.result(answer or "Nie ma potwierdzonego researchu do wznowienia w bieżącej historii.",anchor=kept)
        import sketch_material059
        source = sketch_material059.request(text)
        if source is not None:
            return sketch_material059.generate(self, source)
        import material_chat059
        material_edit = material_chat059.change(text)
        if material_edit is not None:
            return material_chat059.generate(self, update=material_edit)
        photo_path = photo_chat059.import_path(text)
        if photo_path is not None:
            return photo_chat059.load(self, photo_path)
        import surface_transfer059
        transfer_path = surface_transfer059.request(text)
        if transfer_path is not None:
            return surface_transfer059.plan(self, transfer_path)
        import recipe_import059
        recipe_path = recipe_import059.request(text)
        if recipe_path is not None:
            return recipe_import059.load(self, recipe_path)
        import sketch_history059
        operation = sketch_history059.request(text)
        if operation is not None:
            return sketch_history059.handle(self, operation)
        import sketch_surface060
        part_surface=sketch_surface060.request(text)
        if part_surface is not None:
            return sketch_surface060.handle(self,part_surface)
        import sketch_stack_height066
        stack_height=sketch_stack_height066.request(text)
        if stack_height is not None:
            return sketch_stack_height066.handle(self,stack_height)
        import sketch_resize060
        part_resize=sketch_resize060.request(text)
        if part_resize is not None:
            return sketch_resize060.handle(self,part_resize)
        import sketch_corners061
        corners=sketch_corners061.request(text)
        if corners is not None:
            return sketch_corners061.handle(self,corners)
        import sketch_rotate061
        rotate=sketch_rotate061.request(text)
        if rotate is not None:
            return sketch_rotate061.handle(self,rotate)
        import sketch_remove061
        remove=sketch_remove061.request(text)
        if remove is not None:
            return sketch_remove061.handle(self,remove)
        import sketch_move061
        move=sketch_move061.request(text)
        if move is not None:
            return sketch_move061.handle(self,move)
        import sketch_clone061
        clone=sketch_clone061.request(text)
        if clone is not None:
            return sketch_clone061.handle(self,clone)
        import absolute_model064
        custom_layout=absolute_model064.request(text)
        if custom_layout is not None:
            return absolute_model064.handle(self,custom_layout)
        import sketch_assembly062
        assembly=sketch_assembly062.request(text)
        if assembly is not None:
            return sketch_assembly062.handle(self,assembly)
        import sketch_parts060
        component = sketch_parts060.request(text)
        if component is not None:
            return sketch_parts060.handle(self, component)
        import sketch_edit059
        edit = sketch_edit059.request(text)
        if edit is not None:
            return sketch_edit059.edit(self, edit)
        import sketch_map059
        mapped_view = sketch_map059.request(text)
        if mapped_view is not None:
            return sketch_map059.preview(self, mapped_view)
        import sketch_preview059
        view = sketch_preview059.request(text)
        if view is not None:
            return sketch_preview059.preview(self, view, a)
        import pbr_sphere059
        side = pbr_sphere059.request(text)
        if side is not None:
            return pbr_sphere059.preview(self, side)
        import pbr_verify054
        if pbr_verify054.requested(text):return self.result(pbr_verify054.latest(self.db))
        import model_reopen054
        if model_reopen054.requested(text):
            return model_reopen054.reopen(self)
        import photo_reopen054
        if photo_reopen054.requested(text):
            original=photo_reopen054.latest(self.db)
            if original is None:return self.result("Nie ma zachowanego, potwierdzonego zdjęcia w bieżącej historii.")
            answer="Oto ostatnie zapisane wygenerowane zdjęcie. Nie zlecam ponownie generowania."
            self.add("assistant",answer,media_ref=original)
            return {"answer":answer,"history":self.history(),"proposals":self.s.proposals()}

        import learning_report056
        learned=learning_report056.request(text)
        if learned is not None:
            try:answer=learning_report056.run(self.s.m,learned)
            except (ValueError,TypeError):answer="Nie potwierdziłem odczytu lokalnych doświadczeń."
            return self.result(answer,anchor={"kind":"local_chat_history"})

        import local_history052
        history_phrase=local_history052.request(text)
        if history_phrase is not None:
            rows=[]
            for role,content,reset,detail in reversed(self.db.execute("SELECT m.role,m.content,m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id DESC LIMIT 40").fetchall()):
                try:kind=json.loads(detail).get("kind") if detail else None
                except (ValueError,TypeError,AttributeError):kind=None
                rows.append((role,content,reset,kind))
            return self.result(local_history052.result(rows,history_phrase),anchor={"kind":"local_chat_history"})
        import standalone_tools052
        local_tool=standalone_tools052.requested(text)
        if local_tool:
            try:proposal=standalone_tools052.prepare(self.s.w,local_tool)
            except (OSError,ValueError) as e:return self.result("Nie utworzyłem pliku: "+str(e)[:160])
            return self.result("Przygotowałem działający lokalnie szablon HTML "+proposal["path"]+". Zatwierdź zapis nowego pliku w projekcie. Nie użyłem modelu i nie nadpisałem istniejącego kodu.")
        import asset_autoaudit061
        auto_audit=asset_autoaudit061.request(text)
        if auto_audit is not None:
            try:answer=asset_autoaudit061.run(self.s.w,auto_audit)
            except (OSError,ValueError,TypeError,KeyError,UnicodeError):answer=asset_autoaudit061.BAD
            return self.result(answer)
        import asset_autolocate061
        auto_asset=asset_autolocate061.request(text)
        if auto_asset is not None:
            if self.s.w.pending or self.s.w.groups:return self.result("Najpierw zatwierdź lub odrzuć poprzednią poprawkę.")
            try:p,old,new,line=asset_autolocate061.run(self.s.w,auto_asset)
            except (OSError,ValueError,TypeError,KeyError,UnicodeError):return self.result(asset_autolocate061.BAD)
            return self.result(f"Sam znalazłem jedną jawną lokalizację w {p['path']}, wiersz {line}. Przygotowałem zmianę: res://{old} → res://{new}. Zatwierdź zapis. Nie przenoszę plików ani nie uruchamiam Godot.")
        import asset_group_repair063
        group_asset=asset_group_repair063.request(text)
        if group_asset is not None:
            return asset_group_repair063.handle(self,group_asset)
        import asset_repair061
        asset_repair=asset_repair061.request(text)
        if asset_repair is not None:
            if self.s.w.pending or self.s.w.groups:return self.result("Najpierw zatwierdź lub odrzuć poprzednią poprawkę.")
            try:p,old,new,line=asset_repair061.prepare(self.s.w,asset_repair)
            except (OSError,ValueError,TypeError,KeyError,UnicodeError):return self.result(asset_repair061.BAD)
            return self.result(f"Znalazłem jedną pasującą ścieżkę zasobu w wybranym projekcie. Przygotowałem zmianę w {p['path']}, wiersz {line}: res://{old} → res://{new}. Zatwierdź zapis. Nie przenoszę plików ani nie uruchamiam Godot.")
        import error_repair060
        literal_edit=error_repair060.request(text)
        if literal_edit is not None:
            if self.s.w.pending:return self.result("Najpierw zatwierdź lub odrzuć poprzednią poprawkę.")
            try:proposal,old,line=error_repair060.prepare(self.s.w,self.project_key(),a,literal_edit)
            except ValueError as e:return self.result(error_repair060.CHANGED if str(e)==error_repair060.CHANGED else error_repair060.BAD)
            except (OSError,TypeError,KeyError,UnicodeError,SyntaxError):return self.result(error_repair060.BAD)
            return self.result(f"Przygotowałem zmianę komunikatu w {proposal['path']}, wiersz {line}: „{old}” → „{literal_edit[1]}”. Tylko jeden literał tekstowy; pozostały kod bez zmian. Zatwierdź zapis; nie uruchamiałem kodu.")
        import gd_const057
        const=gd_const057.request(text)
        if const is not None:
            if not self.exact_draft_available():return self.result("Najpierw wznów, zatwierdź lub odrzuć wcześniejszą propozycję. Niczego nie zmieniłem.")
            try:proposal=gd_const057.prepare(self.s.w,const)
            except (OSError,ValueError,TypeError,UnicodeError):return self.result("Nie potwierdziłem jednej prostej stałej numerycznej GDScript o podanej starej wartości. Niczego nie zmieniłem.")
            return self.exact_proposal_result(proposal,"Przygotowałem zmianę stałej "+const[0]+" z "+const[1]+" na "+const[2]+" w "+const[3]+". Pozostała treść bez zmian. Zatwierdź zapis; nie uruchamiałem Godot.")
        import ui_label055
        label=ui_label055.request(text)
        if label is not None:
            if not self.exact_draft_available():return self.result("Najpierw wznów, zatwierdź lub odrzuć wcześniejszą propozycję. Niczego nie zmieniłem.")
            try:proposal=ui_label055.prepare(self.s.w,label)
            except (OSError,ValueError,UnicodeError):return self.result("Nie potwierdziłem jednego prostego przypisania .text w "+label[2]+". Niczego nie zmieniłem.")
            return self.exact_proposal_result(proposal,"Przygotowałem zmianę jednego napisu .text w "+label[2]+". Pozostała treść bez zmian. Zatwierdź zapis; nie uruchamiałem Godot.")
        import json_dedup056
        duplicate=json_dedup056.request(text)
        if duplicate is not None:
            if not self.exact_draft_available():return self.result("Najpierw wznów, zatwierdź lub odrzuć wcześniejszą propozycję. Niczego nie zmieniłem.")
            try:proposal,count=json_dedup056.prepare(self.s.w,duplicate)
            except (OSError,ValueError,TypeError,UnicodeError,RecursionError):return self.result("Nie przygotowałem zmiany. Duplikaty muszą dotyczyć identycznych niechronionych liczb, true/false lub null na najwyższym poziomie; wynik musi mieć poprawny JSON bez duplikatów.")
            if not count:return self.result("Nie ma identycznych duplikatów do usunięcia. Niczego nie zapisałem.")
            return self.exact_proposal_result(proposal,f"Przygotowałem usunięcie {count} wcześniejszych identycznych wpisów w {duplicate}. Ostatnie wartości zachowane; zatwierdź zapis.")
        import json_scalar055
        setting=json_scalar055.request(text)
        if setting:
            if not self.exact_draft_available():return self.result("Najpierw wznów, zatwierdź lub odrzuć wcześniejszą propozycję. Niczego nie zmieniłem.")
            try:proposal=json_scalar055.prepare(self.s.w,setting)
            except (OSError,ValueError,UnicodeError,RecursionError):return self.result("Nie zmieniłem JSON: wymagany istniejący klucz najwyższego poziomu, ta sama liczba lub wartość logiczna, poprawny plik bez duplikatów i niechroniony klucz.")
            if proposal is None:return self.result("Parametr ma już tę wartość. Niczego nie zapisałem.")
            return self.exact_proposal_result(proposal,"Przygotowałem zmianę parametru "+setting[0]+" w "+setting[1]+". Pozostała treść bez zmian. Zatwierdź zapis.")
        import json_trailing054
        trailing_path=json_trailing054.request(text)
        if trailing_path is not None:
            try:proposal,count=json_trailing054.prepare(self.s.w,trailing_path)
            except (OSError,ValueError,UnicodeError):return self.result("Nie potwierdziłem wyłącznie końcowych przecinków; JSON nadal niepoprawny, zawiera duplikaty lub przekracza limit. Niczego nie zmieniłem.")
            if not count:return self.result("JSON jest poprawny i nie ma końcowych przecinków. Niczego nie zapisałem.")
            return self.result(f"Przygotowałem usunięcie {count} końcowych przecinków z {trailing_path}. Po zmianie JSON przechodzi ścisłą kontrolę, reszta tekstu pozostaje taka sama. Zatwierdź zapis.")
        import json_format052
        fmt=json_format052.request(text)
        if fmt:
            try:proposal=json_format052.prepare(self.s.w,fmt)
            except (OSError,ValueError,UnicodeError):return self.result("Nie przygotowałem formatowania: plik brakujący, niepoprawny, zawiera duplikaty lub przekracza limit.")
            if proposal is None:return self.result("Plik ma już ten format. Niczego nie zapisałem.")
            return self.result("Przygotowałem formatowanie "+fmt[0]+". Potwierdziłem, że wszystkie znaki danych i wartości zostały zachowane. Zatwierdź zapis; plik nadal niezmieniony.")
        import schema_defaults_repair067
        if schema_defaults_repair067.request(text) is not None:return self.result(schema_defaults_repair067.handle(self,text))
        import json_schema056
        schema=json_schema056.request(text)
        if schema is not None:
            try:answer=json_schema056.run(self.s.w,*schema)
            except (OSError,ValueError,TypeError,UnicodeError,RecursionError):answer="Nie potwierdziłem kontroli: poprawne JSON bez duplikatów i schemat z obsługiwanym prostym podzbiorem są wymagane. Nie pobieram zewnętrznych schematów."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import json_values057
        values=json_values057.request(text)
        if values is not None:
            try:answer=json_values057.run(self.s.w,values)
            except (OSError,ValueError,TypeError,UnicodeError,RecursionError,ArithmeticError):answer="Nie potwierdziłem porównania wartości: wymagane dwa różne poprawne JSON bez duplikatów, mieszczące się w limitach."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import json_shape052
        shape=json_shape052.request(text)
        if shape:
            try:answer=json_shape052.run(self.s.w,shape)
            except (OSError,ValueError,UnicodeError,RecursionError):answer="Nie potwierdziłem struktury: plik brakujący, niepoprawny, zawiera duplikaty lub przekracza limit."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import merge_review059
        review = merge_review059.request(text)
        if review:
            try:
                result = merge_review059.run(self.s.w, review)
            except (OSError, ValueError):
                result = "Nie udało się potwierdzić konfliktów w projekcie."
            return self.result(result, anchor={"kind":"project_read","project":self.project_key()})
        import division_trace059
        division=division_trace059.request(text)
        if division:
            return self.result(division_trace059.run(self.s.w,division),
                               anchor={"kind":"project_read","project":self.project_key()})
        import pending_revision065
        pending_revision=pending_revision065.request(text)
        if pending_revision is not None:
            return pending_revision065.run(self,pending_revision)
        import project_patch_tests065
        if project_patch_tests065.request(text):
            report=review_checks068.run(self)
            return self.result(project_patch_tests065.STALE if report==review_checks068.STALE else report or project_patch_tests065.run(self))
        import pending_contract065
        if pending_contract065.request(text):
            return self.result(pending_contract065.run(self))
        import csv_patch_compare063
        csv_compare=csv_patch_compare063.request(text)
        if csv_compare is not None:
            return csv_patch_compare063.handle(self,csv_compare)
        import typed_condition_repair067
        if typed_condition_repair067.request(text):return self.result(typed_condition_repair067.handle(self,text))
        import typed_function_cases067
        typed_cases=typed_function_cases067.request(text)
        if typed_cases is not None:return typed_function_cases067.handle(self,typed_cases)
        import csv_function_tests063
        csv_tests=csv_function_tests063.request(text)
        if csv_tests is not None:
            return csv_function_tests063.handle(self,csv_tests)
        import function_probe059
        probe=function_probe059.request(text)
        if probe:
            return self.result(function_probe059.run(self.s.w,probe))
        import bounded_repair052
        bounded=bounded_repair052.request(text)
        if bounded:
            if not self.exact_draft_available():return self.result("Najpierw wznów, zatwierdź lub odrzuć wcześniejszą propozycję. Niczego nie zmieniłem.")
            if self.s.w.pending or self.s.w.groups:
                return self.result("Najpierw zapisz lub odrzuć bieżącą propozycję.")
            try:proposal,desc=bounded_repair052.prepare(self.s.w,bounded)
            except (OSError,ValueError,UnicodeError):return self.result("Nie potwierdziłem bezpiecznego, dokładnego wzorca w wybranym pliku. Niczego nie zmieniłem.")
            return self.exact_proposal_result(proposal,"Przygotowałem ograniczoną poprawkę "+bounded[1]+" bez modelu. "+desc+" Nie uruchamiałem projektu. Zatwierdź zapis.")
        import animation_info055
        animation=animation_info055.request(read_text)
        if animation is not None:
            try:answer=animation_info055.run(self.s.w,animation)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem deklaracji Animation w wybranym pliku Godot."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import scene_summary053
        scene=scene_summary053.request(read_text)
        if scene is not None:
            try:answer=scene_summary053.run(self.s.w,scene)
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem zasobów wskazanej sceny Godot."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import gltf_external056
        gltf=gltf_external056.request(read_text)
        if gltf is not None:
            try:answer=gltf_external056.run(self.s.w,gltf)
            except (OSError,ValueError,TypeError,UnicodeError,RecursionError):answer="Nie potwierdziłem deklaracji glTF 2.0. Wymagany poprawny JSON do 80 kB bez duplikatów."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import glb_transforms058
        glb_transform=glb_transforms058.request(read_text)
        if glb_transform is not None:
            try:answer=glb_transforms058.run(self.s.w,glb_transform)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem transformacji węzłów. Wymagany poprawny GLB 2.0."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import glb_texture_compare061,struct
        glb_tex_compare=glb_texture_compare061.request(read_text)
        if glb_tex_compare is not None:
            try:answer=glb_texture_compare061.run(self.s.w,*glb_tex_compare)
            except (OSError,ValueError,TypeError,KeyError,IndexError,UnicodeError,OverflowError,struct.error):answer=glb_texture_compare061.BAD
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import glb_texture058
        glb_tex=glb_texture058.request(read_text)
        if glb_tex is not None:
            try:answer=glb_texture058.run(self.s.w,glb_tex)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem budżetu tekstur. Wymagany poprawny GLB 2.0 z osadzonymi danymi BIN."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import glb_weights059
        glb_weight=glb_weights059.request(read_text)
        if glb_weight is not None:
            try:answer=glb_weights059.run(self.s.w,glb_weight)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem wag szkieletu. Wymagany poprawny GLB 2.0 z osadzonymi danymi BIN."
            return self.result(answer)
        import glb_phone_audit062
        phone_audit=glb_phone_audit062.request(read_text)
        if phone_audit is not None:
            try:answer=glb_phone_audit062.run(self.s.w,*phone_audit)
            except (OSError,ValueError,TypeError,KeyError,IndexError,UnicodeError,OverflowError,struct.error):answer=glb_phone_audit062.BAD
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import glb_uv061
        glb_uv=glb_uv061.request(read_text)
        if glb_uv is not None:
            try:answer=glb_uv061.run(self.s.w,glb_uv)
            except (OSError,ValueError,TypeError,KeyError,IndexError,UnicodeError,OverflowError,struct.error):answer=glb_uv061.BAD
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import glb_indices059
        glb_indices=glb_indices059.request(read_text)
        if glb_indices is not None:
            try:answer=glb_indices059.run(self.s.w,glb_indices)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem indeksów siatek. Wymagany poprawny GLB 2.0 z osadzonymi danymi BIN."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import profile_revision063
        height_revision=profile_revision063.request(text,a)
        if height_revision is not None:
            return profile_revision063.handle(self,a,height_revision)
        import glb_terrain064
        terrain=glb_terrain064.request(text)
        if terrain is not None:
            return glb_terrain064.handle(self,terrain)
        import glb_tube064
        tube=glb_tube064.request(text)
        if tube is not None:
            return glb_tube064.handle(self,tube)
        import glb_hollow_outline067
        hollow_outline=glb_hollow_outline067.request(text)
        if hollow_outline is not None:
            return glb_hollow_outline067.handle(self,hollow_outline)
        import glb_polygon063
        polygon=glb_polygon063.request(text)
        if polygon is not None:
            return glb_polygon063.handle(self,polygon)
        import glb_vessel063
        vessel=glb_vessel063.request(text)
        if vessel is not None:
            return glb_vessel063.handle(self,vessel)
        import glb_lathe063
        lathe=glb_lathe063.request(text)
        if lathe is not None:
            return glb_lathe063.handle(self,lathe)
        import assembly_revision063
        assembly_revision=assembly_revision063.request(text)
        if assembly_revision is not None:
            return assembly_revision063.handle(self,a,assembly_revision)
        import glb_assembly063
        assembly_glb=glb_assembly063.request(text)
        if assembly_glb is not None:
            return glb_assembly063.handle(self,assembly_glb)
        import glb_pbr_bind065
        bound_pbr=glb_pbr_bind065.request(text)
        if bound_pbr is not None:
            return glb_pbr_bind065.handle(self,bound_pbr)
        import glb_map_dedup068
        dedup_maps=glb_map_dedup068.request(text)
        if dedup_maps is not None:
            return glb_map_dedup068.handle(self,dedup_maps)
        import glb_prune068
        prune_glb=glb_prune068.request(text)
        if prune_glb is not None:
            return glb_prune068.handle(self,prune_glb)
        import glb_texture_reduce065
        reduced_textures=glb_texture_reduce065.request(text)
        if reduced_textures is not None:
            return glb_texture_reduce065.handle(self,reduced_textures)
        import glb_index_exact065
        exact_index=glb_index_exact065.request(text)
        if exact_index is not None:
            return glb_index_exact065.handle(self,exact_index)
        import glb_grid_instances065
        grid_instances=glb_grid_instances065.request(text)
        if grid_instances is not None:
            return glb_grid_instances065.handle(self,grid_instances)
        import glb_loft065
        loft=glb_loft065.request(text)
        if loft is not None:
            return glb_loft065.handle(self,loft)
        import glb_wall_open065
        wall=glb_wall_open065.request(text)
        if wall is not None:
            return glb_wall_open065.handle(self,wall)
        import dynamic_collision068
        dynamic_collision=dynamic_collision068.request(text)
        if dynamic_collision is not None:
            return dynamic_collision068.handle(self,dynamic_collision)
        import glb_godot_collision065
        collision_glb=glb_godot_collision065.request(text)
        if collision_glb is not None:
            return glb_godot_collision065.handle(self,collision_glb)
        import glb_bezier_sweep066
        bezier=glb_bezier_sweep066.request(text)
        if bezier is not None:
            return glb_bezier_sweep066.handle(self,bezier)
        import glb_uv_project066
        uv_project=glb_uv_project066.request(text)
        if uv_project is not None:
            return glb_uv_project066.handle(self,uv_project)
        import glb_surface_tune066
        surface_tune=glb_surface_tune066.request(text)
        if surface_tune is not None:
            return glb_surface_tune066.handle(self,surface_tune)
        import glb_extract069
        extract=glb_extract069.request(text)
        if extract is not None:
            return glb_extract069.handle(self,extract)
        import glb_relative_place066
        relative_place=glb_relative_place066.request(text)
        if relative_place is not None:
            return glb_relative_place066.handle(self,relative_place)
        import glb_orient069
        orient=glb_orient069.request(text)
        if orient is not None:
            return glb_orient069.handle(self,orient)
        import glb_mirror067
        mirror=glb_mirror067.request(text)
        if mirror is not None:
            return glb_mirror067.handle(self,mirror)
        import glb_fit_dims069
        fit_dims=glb_fit_dims069.request(text)
        if fit_dims is not None:
            return glb_fit_dims069.handle(self,fit_dims)
        import glb_fit062
        fit_glb=glb_fit062.request(text)
        if fit_glb is not None:
            return glb_fit062.handle(self,fit_glb)
        import glb_visual_compare062
        visual_compare=glb_visual_compare062.request(text)
        if visual_compare is not None:
            return glb_visual_compare062.handle(self,visual_compare)
        import glb_preview060
        preview_glb=glb_preview060.request(text)
        if preview_glb is not None:
            return glb_preview060.handle(self,preview_glb)
        import glb_compare061,struct
        compare_glb=glb_compare061.request(read_text)
        if compare_glb is not None:
            try:answer=glb_compare061.run(self.s.w,*compare_glb)
            except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,UnicodeError,struct.error):answer=glb_compare061.BAD
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import glb_scene060
        scene=glb_scene060.request(read_text)
        if scene is not None:
            try:answer=glb_scene060.run(self.s.w,scene)
            except (OSError,ValueError,TypeError,UnicodeError,IndexError,KeyError):answer="Nie potwierdziłem wymiarów sceny. Obsługuję poprawny statyczny GLB z osadzonymi pozycjami, bez skinningu, morphów i rozszerzeń geometrii."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import glb_bounds059
        glb_bounds=glb_bounds059.request(read_text)
        if glb_bounds is not None:
            try:answer=glb_bounds059.run(self.s.w,glb_bounds)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem wymiarów siatek. Wymagany poprawny GLB 2.0 z osadzonymi danymi BIN."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import glb_animtime058
        glb_times=glb_animtime058.request(read_text)
        if glb_times is not None:
            try:answer=glb_animtime058.run(self.s.w,glb_times)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem czasów animacji. Wymagany poprawny GLB 2.0 z osadzonymi danymi BIN."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import obj_to_glb063
        obj_convert=obj_to_glb063.request(text)
        if obj_convert is not None:
            return obj_to_glb063.handle(self,obj_convert)
        import obj_audit059
        obj= obj_audit059.request(read_text)
        if obj is not None:
            try:answer=obj_audit059.run(self.s.w,obj)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem modelu OBJ. Wymagany prosty tekstowy OBJ do 2 MB."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import glb_summary053
        glb=glb_summary053.request(read_text)
        if glb is not None:
            try:answer=glb_summary053.run(self.s.w,glb)
            except (OSError,ValueError,TypeError,AttributeError,RecursionError):answer="Nie potwierdziłem metadanych GLB 2.0 w wybranym pliku."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_masks059
        masks=godot_masks059.request(read_text)
        if masks is not None:
            try:answer=godot_masks059.run(self.s.w,masks)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem masek kolizji. Wymagane dwa różne jednoznaczne węzły tego samego wymiaru z jawną warstwą i maską."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_collisions059
        collision=godot_collisions059.request(read_text)
        if collision is not None:
            try:answer=godot_collisions059.run(self.s.w,collision)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem deklaracji kształtów kolizji. Wymagana prosta scena Godot .tscn UTF-8 do 80 kB."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_tracks057
        tracks=godot_tracks057.request(read_text)
        if tracks is not None:
            try:answer=godot_tracks057.run(self.s.w,tracks)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem celów animacji. Wymagany samodzielny zasób Animation .tres i wskazana scena .tscn, UTF-8 do 80 kB."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_groups059
        groups=godot_groups059.request(read_text)
        if groups is not None:
            try:answer=godot_groups059.run(self.s.w,groups)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem grup; wymagane proste deklaracje sceny i skrypt UTF-8 do 80 kB."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_nodes057
        nodes=godot_nodes057.request(read_text)
        if nodes is not None:
            try:answer=godot_nodes057.run(self.s.w,nodes)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem ścieżek węzłów; wymagane proste deklaracje sceny i skrypt UTF-8 do 80 kB."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_preloads060
        if godot_preloads060.requested(read_text):
            try:answer=godot_preloads060.run(self.s.w)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem zależności skryptów; wybierz folder zawierający project.godot."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_classes060
        if godot_classes060.requested(read_text):
            try:answer=godot_classes060.run(self.s.w)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem klas globalnych; wybierz folder zawierający project.godot."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_connections060
        connections=godot_connections060.request(read_text)
        if connections is not None:
            try:answer=godot_connections060.run(self.s.w,connections)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem deklaracji połączeń sygnałów sceny."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_signals057
        signal=godot_signals057.request(read_text)
        if signal is not None:
            try:answer=godot_signals057.run(self.s.w,signal)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem sygnałów; wymagany prosty skrypt UTF-8 do 80 kB bez klas wewnętrznych ani tekstu wielowierszowego."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_orm057
        orm=godot_orm057.request(read_text)
        if orm is not None:
            try:answer=godot_orm057.run(self.s.w,orm)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem deklaracji ORM: wymagany prosty materiał Godot 4 .tres i wskazany lokalny PNG; niestandardowe lub pośrednie formaty pozostają nieznane."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_exports057
        exports=godot_exports057.request(read_text)
        if exports is not None:
            try:answer=godot_exports057.run(self.s.w,exports)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem eksportów; wymagany prosty skrypt UTF-8 i jawne powiązanie ze skryptem korzenia sceny."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_scene_cycles058
        if godot_scene_cycles058.requested(read_text):
            try:answer=godot_scene_cycles058.run(self.s.w)
            except (OSError,ValueError,UnicodeError):answer="Nie potwierdziłem cykli scen; wybierz katalog projektu zawierający project.godot."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import import_cycles057
        if import_cycles057.requested(read_text):
            try:answer=import_cycles057.run(self.s.w)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem cykli importów; wybierz folder źródeł Python."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_uid059
        if godot_uid059.requested(read_text):
            try:answer=godot_uid059.run(self.s.w)
            except (OSError,ValueError,UnicodeError):answer="Nie potwierdziłem plików UID; wybierz folder zawierający project.godot."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_missing055
        if godot_missing055.requested(read_text):
            try:answer=godot_missing055.run(self.s.w)
            except (OSError,ValueError,UnicodeError):answer="Nie potwierdziłem zasobów; wybierz folder zawierający project.godot."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_input_usage054
        if godot_input_usage054.requested(read_text):
            try:answer=godot_input_usage054.run(self.s.w)
            except (OSError,ValueError,UnicodeError):answer="Nie potwierdziłem porównania akcji; wybierz folder zawierający project.godot."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_input054
        if godot_input054.requested(read_text):
            try:answer=godot_input054.run(self.s.w)
            except (OSError,ValueError,UnicodeError):answer="Nie potwierdziłem mapowania; wybierz folder zawierający project.godot."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_phone_ready062
        if godot_phone_ready062.request(read_text):
            try:answer=godot_phone_ready062.run(self.s.w)
            except (OSError,ValueError,TypeError,UnicodeError):answer=godot_phone_ready062.BAD
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import startup_progress063
        progress=startup_progress063.request(text)
        if progress:
            return self.result(startup_progress063.handle(self,progress),anchor={"kind":"local_chat_history"})
        import startup_plan062
        if startup_plan062.request(text):
            return self.result(startup_plan062.handle(self),anchor={"kind":"local_chat_history"})
        import godot_startup062
        if godot_startup062.request(read_text):
            try:answer=godot_startup062.run(self.s.w)
            except (OSError,ValueError,TypeError,UnicodeError):answer=godot_startup062.BAD
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_android_export061
        if godot_android_export061.request(read_text):
            try:answer=godot_android_export061.run(self.s.w)
            except (OSError,ValueError,TypeError,UnicodeError):answer=godot_android_export061.BAD
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import godot_summary053
        if godot_summary053.request(read_text):
            try:answer=godot_summary053.run(self.s.w)
            except (OSError,ValueError,UnicodeError):answer="Nie potwierdziłem projektu Godot; wybierz folder zawierający project.godot."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import dependencies055
        deps=dependencies055.request(read_text)
        if deps is not None:
            try:answer=dependencies055.run(self.s.w,deps)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem deklaracji zależności w pliku "+deps+"."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import python_local_import064
        import_fix=python_local_import064.request(text)
        if import_fix is not None:
            try:answer=python_local_import064.prepare(self.s.w,*import_fix)
            except (OSError,ValueError,TypeError,UnicodeError,SyntaxError,RecursionError):answer=python_local_import064.BAD
            return self.result(answer)
        import requirements_repair062
        req_entry=requirements_repair062.request(text)
        if req_entry is not None:
            try:extra=requirements_repair062.prepare(self.s.w,req_entry)
            except (OSError,ValueError,TypeError,UnicodeError):return self.result(requirements_repair062.BAD)
            return self.result(requirements_repair062.answer(extra))
        import python_dependency_research063
        dep_research=python_dependency_research063.request(text)
        if dep_research is not None:
            return python_dependency_research063.handle(self,dep_research)
        import python_lexical063
        lexical=python_lexical063.request(read_text)
        if lexical is not None:
            return self.result(python_lexical063.run(self,lexical),anchor={"kind":"project_read","project":self.project_key()})
        import project_import_audit065
        if project_import_audit065.request(read_text):
            return self.result(project_import_audit065.run(self),anchor={"kind":"project_read","project":self.project_key()})
        import python_call_audit064
        call_audit064=python_call_audit064.request(read_text)
        if call_audit064 is not None:
            return self.result(python_call_audit064.run(self,call_audit064),anchor={"kind":"project_read","project":self.project_key()})
        import python_cycles063
        cycles=python_cycles063.request(read_text)
        if cycles is not None:
            try:answer=python_cycles063.run(self.s.w,cycles)
            except (OSError,ValueError,UnicodeError):answer=python_cycles063.BAD
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import python_startup062
        py_entry=python_startup062.request(read_text)
        if py_entry is not None:
            try:answer=python_startup062.run(self.s.w,py_entry)
            except (OSError,ValueError,UnicodeError):answer=python_startup062.BAD
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import python_imports052
        imports=python_imports052.request(read_text)
        if imports is not None:
            try:answer=python_imports052.run(self.s.w,imports)
            except (OSError,ValueError,UnicodeError):answer="Nie udało się odczytać wskazanego pliku Python."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import markdown_links056
        md_links=markdown_links056.request(read_text)
        if md_links is not None:
            try:answer=markdown_links056.run(self.s.w,md_links)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie udało się potwierdzić linków w pliku Markdown."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import html_assets052
        html=html_assets052.request(read_text)
        if html is not None:
            try:answer=html_assets052.run(self.s.w,html)
            except (OSError,ValueError,UnicodeError):answer="Nie udało się odczytać wskazanego pliku HTML."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import csv_match057
        match=csv_match057.request(read_text)
        if match is not None:
            try:answer=csv_match057.run(self.s.w,*match)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem porównania kluczy: wymagane dwa różne CSV z jednoznacznym separatorem i wskazanym pojedynczym nagłówkiem."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import markdown_html058
        markdown_copy=markdown_html058.request(text)
        if markdown_copy is not None:
            try:answer=markdown_html058.run(self.s.w,markdown_copy)
            except FileExistsError:answer="Nie nadpisałem istniejącego pliku. Wskaż nową nazwę HTML."
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem zapisu HTML. Wymagany tekst UTF-8 i zamknięte bloki kodu, maks. 80 kB wejścia i 512 KiB wyniku. Nie nadpisuję plików."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import csv_json058
        csvjson=csv_json058.request(text)
        if csvjson is not None:
            try:answer=csv_json058.run(self.s.w,csvjson)
            except FileExistsError:answer="Nie nadpisałem istniejącego pliku. Wskaż nową nazwę JSON."
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem zapisu JSON. Wymagany poprawny CSV, jednoznaczny separator, niepowtórzone nagłówki i zgodne rekordy; maks. 80 kB wejścia i 512 KiB wyniku. Nie nadpisuję plików."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import csv_keys057
        keys=csv_keys057.request(read_text)
        if keys is not None:
            try:answer=csv_keys057.run(self.s.w,*keys)
            except (OSError,ValueError,UnicodeError):answer="Nie potwierdziłem duplikatów CSV w wybranym pliku."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import csv_chart060
        csv_chart=csv_chart060.request(text)
        if csv_chart is not None:
            return csv_chart060.handle(self,csv_chart)
        import csv_group055
        grouped=csv_group055.request(read_text)
        if grouped is not None:
            try:answer=csv_group055.run(self.s.w,*grouped)
            except (OSError,ValueError,UnicodeError):answer="Nie potwierdziłem danych CSV do grupowania."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import csv_stats054
        csv_stats=csv_stats054.request(read_text)
        if csv_stats is not None:
            try:answer=csv_stats054.run(self.s.w,*csv_stats)
            except (OSError,ValueError,UnicodeError):answer="Nie potwierdziłem danych CSV w wybranym pliku."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import csv_check053
        csv=csv_check053.request(read_text)
        if csv is not None:
            try:answer=csv_check053.run(self.s.w,csv)
            except (OSError,ValueError,UnicodeError):answer="Nie potwierdziłem struktury CSV w wybranym pliku."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import normal_height058
        normal_request=normal_height058.request(text)
        if normal_request is not None:
            try:answer=normal_height058.run(self.s.w,normal_request)
            except FileExistsError:answer="Nie nadpisałem istniejącej mapy. Wskaż nową nazwę PNG."
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem zapisu mapy normalnej. Wymagana nieprzezroczysta mapa wysokości w szarościach; tryb bezszwowy wymaga równych przeciwległych krawędzi."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import atlas058
        atlas_request=atlas058.request(text)
        if atlas_request is not None:
            try:answer=atlas058.run(self.s.w,atlas_request)
            except FileExistsError:answer="Nie nadpisałem istniejącego atlasu. Wskaż nową nazwę PNG."
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem zapisu atlasu. Wymagane cztery różne PNG RGB/RGBA o jednakowych wymiarach, wynik do 1 megapiksela."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import board_png056
        board=board_png056.request(text)
        if board is not None:
            try:png,w,h=board_png056.run(self.s.w,*board)
            except (OSError,ValueError,TypeError,zlib.error):return self.result("Nie przygotowałem zestawienia. Wymagane dwa różne obsługiwane PNG 8-bit, wynik maks. 1 megapiksel.")
            return self.result(f"Zestawienie PNG {w} × {h}, bez skalowania: pierwszy obraz z lewej, drugi z prawej, 8 px przezroczystej przerwy. Dokładne wartości kanałów; profile kolorów i metadane pominięte. Oryginały bez zmian.",anchor={"kind":"comparison_png"},photo_image=base64.b64encode(png).decode())
        import image_diff055
        image_diff=image_diff055.request(text)
        if image_diff is not None:
            try:png,answer=image_diff055.run(self.s.w,*image_diff)
            except (OSError,ValueError,TypeError,zlib.error):return self.result("Nie potwierdziłem porównania obrazów. Wymagane dwa różne nieprzezroczyste PNG 8-bit o tych samych wymiarach, maks. 1 megapiksel.")
            return self.result(answer,anchor={"kind":"diff_png"},photo_image=base64.b64encode(png).decode())
        import resize_png055
        resize=resize_png055.request(text)
        if resize is not None:
            try:png,w,h,tw,th=resize_png055.run(self.s.w,*resize)
            except (OSError,ValueError,TypeError,zlib.error):return self.result("Nie przygotowałem kopii PNG. Wymagany mniejszy wymiar 16–1024 px, nieprzezroczysty PNG 8-bit i oba boki wyniku co najmniej 16 px.")
            return self.result(f"Przygotowałem kopię PNG {w} × {h} → {tw} × {th}, z zachowaniem proporcji po zaokrągleniu. Oryginał bez zmian. Zapisz kopię poniżej.",anchor={"kind":"resized_png"},photo_image=base64.b64encode(png).decode())
        import wav_fade059
        wavfade=wav_fade059.request(text)
        if wavfade is not None:
            try:answer=wav_fade059.run(self.s.w,wavfade)
            except FileExistsError:answer="Nie nadpisałem istniejącego pliku. Wskaż nową nazwę kopii WAV."
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem kopii z wyciszeniem. Wymagany prosty WAV PCM 16-bit mono/stereo do 8 MiB i nienakładające się brzegi 1–5000 ms."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import wav_mono059
        wavmono=wav_mono059.request(text)
        if wavmono is not None:
            try:answer=wav_mono059.run(self.s.w,wavmono)
            except FileExistsError:answer="Nie nadpisałem istniejącego pliku. Wskaż nową nazwę kopii WAV."
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem kopii mono. Wymagany prosty stereo WAV PCM 16-bit, do 8 MiB."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import wav_peak058
        wavpeak=wav_peak058.request(text)
        if wavpeak is not None:
            try:answer=wav_peak058.run(self.s.w,wavpeak)
            except FileExistsError:answer="Nie nadpisałem istniejącego pliku. Wskaż nową nazwę kopii WAV."
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem normalizacji. Wymagany prosty WAV PCM 16-bit z niezerowymi próbkami, do 8 MiB."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import wav_trim057
        wavtrim=wav_trim057.request(text)
        if wavtrim is not None:
            try:answer=wav_trim057.run(self.s.w,wavtrim)
            except FileExistsError:answer="Nie nadpisałem istniejącego pliku. Wskaż nową nazwę kopii WAV."
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem zapisu kopii WAV. Wymagany prosty PCM 16-bit, 1–2 kanały, 8–96 kHz, do 8 MiB, z zerowymi ramkami na brzegach. Nie nadpisuję oryginału; po błędzie zapisu sprawdź nazwę kopii."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import wav_check055
        wav=wav_check055.request(read_text)
        if wav is not None:
            try:answer=wav_check055.run(self.s.w,wav)
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem WAV. Wymagany RIFF PCM 16-bit, 1–2 kanały, 8–96 kHz, maks. 8 MB."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import tile_edges057
        edge=tile_edges057.request(read_text)
        if edge is not None:
            try:answer=tile_edges057.run(self.s.w,edge)
            except (OSError,ValueError,TypeError,zlib.error):answer="Nie potwierdziłem krawędzi. Wymagany PNG 8-bit bez przeplotu, co najmniej 2 × 2, maks. 1 megapiksel i 8 MiB."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import png_channel059
        channel=png_channel059.request(text)
        if channel is not None:
            try:answer=png_channel059.run(self.s.w,channel)
            except FileExistsError:answer="Nie nadpisałem istniejącego pliku. Wskaż nową nazwę kopii PNG."
            except (OSError,ValueError,TypeError,zlib.error):answer="Nie potwierdziłem wydzielenia kanału. Wymagany obsługiwany PNG 8-bit z tym kanałem."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import pbr_project_preview062
        pbr_preview=pbr_project_preview062.request(text)
        if pbr_preview is not None:
            return pbr_project_preview062.handle(self,pbr_preview)
        import pbr_project_audit062
        pbr_folder=pbr_project_audit062.request(read_text)
        if pbr_folder is not None:
            try:answer=pbr_project_audit062.run(self.s.w,pbr_folder)
            except (OSError,ValueError,TypeError,zlib.error):answer=pbr_project_audit062.BAD
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import pbr_pack057
        packed=pbr_pack057.request(text)
        if packed is not None:
            try:png,w,h=pbr_pack057.run(self.s.w,*packed)
            except (OSError,ValueError,TypeError,zlib.error):return self.result("Nie spakowałem map PBR. Wymagane trzy różne PNG w skali szarości 8-bit, bez przeplotu, o tych samych wymiarach, maks. 1 megapiksel każda.")
            return self.result(f"Spakowałem mapy PBR do osobnego RGB PNG {w} × {h}: R = AO, G = roughness, B = metallic. Próbki zachowane dokładnie; metadane PNG pominięte. Oryginały bez zmian. W silniku ustaw teksturę jako dane liniowe i odczyt kanałów zgodnie z mapowaniem. Zapisz kopię poniżej.",anchor={"kind":"resized_png"},photo_image=base64.b64encode(png).decode())
        import texture_quilt066
        quilt=texture_quilt066.request(text)
        if quilt is not None:
            return texture_quilt066.handle(self,quilt)
        import texture_edges_repair062
        edge_fix=texture_edges_repair062.request(text)
        if edge_fix is not None:
            try:png,w,h=texture_edges_repair062.run(self.s.w,*edge_fix)
            except (OSError,ValueError,TypeError,zlib.error):return self.result(texture_edges_repair062.BAD)
            return self.result(texture_edges_repair062.answer(w,h,edge_fix[1]),anchor={"kind":"resized_png"},photo_image=base64.b64encode(png).decode())
        import normal_normalize062
        normalize=normal_normalize062.request(text)
        if normalize is not None:
            try:png,w,h,changed,zero,hidden=normal_normalize062.run(self.s.w,normalize)
            except (OSError,ValueError,TypeError,zlib.error):return self.result(normal_normalize062.BAD)
            return self.result(normal_normalize062.answer(w,h,changed,zero,hidden),anchor={"kind":"resized_png"},photo_image=base64.b64encode(png).decode())
        import normal_y057
        normal=normal_y057.request(text)
        if normal is not None:
            try:png,w,h=normal_y057.run(self.s.w,normal)
            except (OSError,ValueError,TypeError,zlib.error):return self.result("Nie przygotowałem kopii mapy normalnej. Wymagany RGB/RGBA PNG 8-bit, bez przeplotu, maks. 1 megapiksel.")
            return self.result(f"Odwróciłem kanał Y (zielony) mapy normalnej {w} × {h}: G → 255 − G. Pozostałe kanały zachowane dokładnie; metadane PNG pominięte. Nie wykrywam automatycznie konwencji OpenGL/DirectX. Oryginał bez zmian. Zapisz kopię poniżej.",anchor={"kind":"resized_png"},photo_image=base64.b64encode(png).decode())
        import crop_png061
        rect=crop_png061.request(text)
        if rect is not None:
            try:png,w,h,tw,th,x,y,ch=crop_png061.run(self.s.w,*rect)
            except (OSError,ValueError,TypeError,zlib.error):return self.result(crop_png061.BAD)
            return self.result(crop_png061.answer(w,h,tw,th,x,y,ch),anchor={"kind":"resized_png"},photo_image=base64.b64encode(png).decode())
        import trim_png056
        trim=trim_png056.request(text)
        if trim is not None:
            try:png,w,h,tw,th,x,y=trim_png056.run(self.s.w,trim)
            except (OSError,ValueError,TypeError,zlib.error):return self.result("Nie przygotowałem kopii. Wymagany RGBA PNG 8-bit, bez przeplotu, z widocznymi pikselami i całkowicie przezroczystym marginesem.")
            return self.result(f"Przygotowałem przyciętą kopię PNG {w} × {h} → {tw} × {th}; początek x {x}, y {y}. Zachowałem dokładne kanały RGBA w obszarze; metadane PNG pominięte. Oryginał bez zmian. Zapisz kopię poniżej.",anchor={"kind":"resized_png"},photo_image=base64.b64encode(png).decode())
        import normal_audit059
        normal_audit=normal_audit059.request(read_text)
        if normal_audit is not None:
            try:answer=normal_audit059.run(self.s.w,normal_audit)
            except (OSError,ValueError,TypeError,zlib.error):answer="Nie potwierdziłem wektorów normalnych. Wymagany obsługiwany RGB/RGBA PNG 8-bit."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import silhouette_glb060
        silhouette=silhouette_glb060.request(text)
        if silhouette is not None:
            return silhouette_glb060.handle(self,silhouette)
        import png_alpha056
        alpha=png_alpha056.request(read_text)
        if alpha is not None:
            try:answer=png_alpha056.run(self.s.w,alpha)
            except (OSError,ValueError,TypeError,zlib.error):answer="Nie potwierdziłem kanału alfa. Wymagany PNG 8-bit bez przeplotu, palety i tRNS, maks. 1 megapiksel i 8 MiB."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import image_palette055
        palette=image_palette055.request(read_text)
        if palette is not None:
            try:answer=image_palette055.run(self.s.w,palette)
            except (OSError,ValueError,TypeError,UnicodeError,zlib.error):answer="Nie potwierdziłem palety pliku "+palette+". Wymagany nieprzezroczysty PNG 8-bit 16–2048 px, maks. 8 MB, bez przeplotu."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import svg_info056
        svg=svg_info056.request(read_text)
        if svg is not None:
            try:answer=svg_info056.run(self.s.w,svg)
            except (OSError,ValueError,TypeError,UnicodeError,svg_info056.ET.ParseError):answer="Nie potwierdziłem SVG: wymagany poprawny SVG UTF-8 bez DTD/ENTITY, maks. 512 KiB i 5000 elementów."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import webp_info059
        webp=webp_info059.request(read_text)
        if webp is not None:
            try:answer=webp_info059.run(self.s.w,webp)
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem nagłówków WebP w wybranym pliku."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import jpeg_info056
        jpeg=jpeg_info056.request(read_text)
        if jpeg is not None:
            try:answer=jpeg_info056.run(self.s.w,jpeg)
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem nagłówków JPEG w wybranym pliku."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import png_info052
        png=png_info052.request(read_text)
        if png is not None:
            try:answer=png_info052.run(self.s.w,png)
            except (OSError,ValueError,UnicodeError):answer="Nie potwierdziłem nagłówka PNG w wybranym pliku."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import numeric_matrix056
        matrix=numeric_matrix056.request(text)
        if matrix is not None:
            try:answer=numeric_matrix056.run(self.s.w,matrix)
            except (OSError,ValueError,TypeError,UnicodeError,RecursionError):answer="Nie potwierdziłem danych testowych. CSV musi mieć 1–20 rekordów liczbowych i nagłówki arg1…arg4 oraz expected (tyle argumentów, ile potrzebuje funkcja)."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import numeric_sample052
        sample=numeric_sample052.request(text)
        if sample:
            try:answer=numeric_sample052.run(self.s.w,sample)
            except (OSError,ValueError,UnicodeError):answer="Nie udało się potwierdzić przykładu w wybranym pliku."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import script_assets052
        script=script_assets052.request(text)
        if script is not None:
            try:answer=script_assets052.run(self.s.w,script)
            except (OSError,ValueError,UnicodeError):answer="Nie udało się potwierdzić zasobów. Wybierz folder z project.godot i podaj istniejący skrypt."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import crash_compare062
        logs=crash_compare062.request(read_text)
        if logs is not None:
            evidence={"kind":"project_read","project":self.project_key()}
            try:
                if not logs:raise ValueError()
                answer,ids=crash_compare062.run_evidence(self.s.w,*logs)
                evidence.update(scope="crashcompare062",crash_categories062=ids)
            except (OSError,ValueError,TypeError,UnicodeError):answer=crash_compare062.BAD
            return self.result(answer,anchor=evidence)
        import crash_research062
        if crash_research062.request(text):
            ids=crash_research062.plan(a,self.project_key())
            answer,evidence=crash_research062.run(ids,progress=progress,preview=preview)
            return self.result(answer,anchor=evidence or a)
        import trace_audit052
        trace_log=trace_audit052.requested(text)
        if trace_log is not None:
            try:answer=trace_audit052.run(self.s.w,trace_log)
            except (OSError,ValueError,UnicodeError):answer="Nie udało się odczytać wskazanego raportu."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import model_storage053
        if model_storage053.request(text):
            return self.result(model_storage053.report(Path(__file__).resolve().parent))
        import model_integrity052
        if model_integrity052.requested(text):
            try:answer=model_integrity052.run(self.s.agent.model)
            except (OSError,ValueError):answer="Nie udało się potwierdzić integralności wybranego modelu."
            return self.result(answer)
        import json_keys052
        duplicate_key_path=json_keys052.requested(read_text)
        if duplicate_key_path is not None:
            try:answer=json_keys052.run(self.s.w,duplicate_key_path)
            except (OSError,ValueError,UnicodeError):answer="Nie udało się odczytać wskazanego pliku JSON."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import todo_audit054
        if todo_audit054.request(text):
            try:answer=todo_audit054.run(self.s.w)
            except (OSError,ValueError,UnicodeError):answer="Nie udało się sprawdzić znaczników zadań."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import symbol_preview054
        symbol_index=symbol_preview054.request(text)
        if symbol_index is not None:
            answer=symbol_preview054.preview(self.s.w,a,self.project_key(),symbol_index)
            keep=a if isinstance(a,dict) and a.get("kind")=="project_read" and a.get("project")==self.project_key() and isinstance(a.get("symbol_candidates"),list) else {"kind":"project_read","project":self.project_key()}
            return self.result(answer,anchor=keep)
        import call_find055
        call=call_find055.request(text)
        if call is not None:
            try:answer=call_find055.run(self.s.w,call)
            except (OSError,ValueError,UnicodeError):answer="Nie udało się sprawdzić kandydatów wywołań."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import text_encoding056
        encoding=text_encoding056.request(read_text)
        if encoding is not None:
            try:answer=text_encoding056.run(self.s.w,encoding)
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem kodowania; wymagany dostępny plik tekstowy do 80 kB."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import file_selection067
        file_selection=file_selection067.request(text)
        if file_selection is not None:return file_selection067.handle(self,a,file_selection)
        import file_locator056
        locate=file_locator056.request(read_text)
        if locate is not None:
            details=[]
            try:answer,located=file_locator056.run(self.s.w,locate,details)
            except (OSError,ValueError,TypeError):answer,located="Nie udało się potwierdzić położenia pliku.",None;details=[]
            if details:answer+=file_choice_memory069.suggest(self,locate,details)
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key(),"located_path":located,**({"locator_name067":locate,"locator_candidates067":details} if details else {})})
        if file_locator056.follow(text):
            located=file_locator056.selected(a,self.project_key())
            if located is None:return self.result("Najpierw znajdź jeden plik w bieżącym projekcie; nie zgaduję, który plik sprawdzić.")
            import file_diagnosis056
            try:answer=file_diagnosis056.run(self.s.w,located)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem diagnozy znalezionego pliku."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import file_diagnosis056
        diagnostic=file_diagnosis056.request(text)
        if diagnostic is not None:
            try:answer=file_diagnosis056.run(self.s.w,diagnostic)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem diagnozy. Wybierz dostępny plik JSON, GDScript lub Python w projekcie."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import credential_check055
        credential=credential_check055.request(text)
        if credential is not None:
            try:answer=credential_check055.run(self.s.w,credential)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem kontroli danych dostępowych w wybranym pliku."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import zip_compare058
        archive_pair=zip_compare058.request(read_text)
        if archive_pair is not None:
            try:answer=zip_compare058.run(self.s.w,*archive_pair)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem porównania archiwów. Sprawdź dwa lokalne ZIP/APK bez niebezpiecznych lub powtórzonych ścieżek, do 2 GiB i 20 000 wpisów."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import zip_metadata056
        zipped=zip_metadata056.request(read_text)
        if zipped is not None:
            try:answer=zip_metadata056.run(self.s.w,zipped)
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem metadanych ZIP; wymagane pojedyncze archiwum bez ZIP64 do 2 GiB, maks. 1000 wpisów i 2 MiB katalogu."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import file_hash055
        filehash=file_hash055.request(read_text)
        if filehash is not None:
            try:answer=file_hash055.run(self.s.w,*filehash)
            except (OSError,ValueError,TypeError):answer="Nie potwierdziłem sumy SHA-256; plik musi być dostępny lokalnie i mieć maks. 64 MiB."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import duplicate_func055
        dupfunc=duplicate_func055.request(read_text)
        if dupfunc is not None:
            try:answer=duplicate_func055.run(self.s.w,dupfunc)
            except (OSError,ValueError,TypeError,UnicodeError):answer="Nie potwierdziłem deklaracji funkcji w wybranym pliku GDScript."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import symbol_find054
        symbol=symbol_find054.request(read_text)
        if symbol is not None:
            details=[]
            try:answer=symbol_find054.run(self.s.w,symbol,details)
            except (OSError,ValueError,UnicodeError):answer="Nie udało się sprawdzić deklaracji funkcji.";details=[]
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key(),"symbol_candidates":details})
        import textdiff053
        diff_request=textdiff053.request(read_text)
        if diff_request:
            try:answer=textdiff053.run(self.s.w,diff_request)
            except (OSError,ValueError,UnicodeError):answer="Nie potwierdziłem porównania tekstowego wybranych plików."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import texture_budget054
        if texture_budget054.requested(read_text):
            try:answer=texture_budget054.run(self.s.w)
            except (OSError,ValueError):answer="Nie udało się potwierdzić szacunku pamięci tekstur."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import asset_usage061
        usage=asset_usage061.request(read_text)
        if usage is not None:
            try:answer=asset_usage061.run(self.s.w,usage)
            except (OSError,ValueError,UnicodeError):answer=asset_usage061.BAD
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import asset_duplicates061
        if asset_duplicates061.request(read_text):
            try:answer=asset_duplicates061.run(self.s.w)
            except (OSError,ValueError):answer="Nie potwierdziłem duplikatów zasobów w wybranym projekcie."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import project_sizes054
        if project_sizes054.request(read_text):
            try:answer=project_sizes054.run(self.s.w)
            except (OSError,ValueError):answer="Nie udało się potwierdzić rozmiarów plików."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import project_audit052
        audit=project_audit052.command(read_text)
        if audit:
            try:answer=project_audit052.run(self.s.w,audit)
            except (ValueError,OSError,UnicodeError) as exc:answer="Nie udało się wykonać odczytu projektu: "+str(exc)[:160]
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import static_check051
        syntax_path=static_check051.requested(read_text)
        if syntax_path is not None:
            try:answer=static_check051.result(self.s.w,syntax_path)
            except (ValueError,OSError,UnicodeError) as e:answer="Nie udało się odczytać pliku: "+str(e)[:250]
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import last_edit_check056
        if last_edit_check056.requested(text):
            return self.result(last_edit_check056.run(self.s),anchor={"kind":"project_read","project":self.project_key()})

        import edit_history051
        if edit_history051.requested(text):
            try:answer=self.s.edit_history.summary(self.s.undo.scope(self.s.w))
            except (ValueError,OSError):answer="Nie udało się odczytać lokalnej historii projektu."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import recovery_copy051
        if recovery_copy051.requested(text):
            try:
                path,copy=recovery_copy051.prepare(self.s)
                return self.result("Przygotowałem oddzielną kopię sprzed zmiany "+path+". Pobierz ZIP i sprawdź oryginał. Nie nadpisałem projektu.",recovery_copy=copy)
            except (ValueError,OSError) as e:
                return self.result("Nie przygotowałem kopii: "+str(e)[:250])
        from undo050 import requested
        if requested(text):
            try:
                path=self.s.undo.propose(self.s.w)
                return self.result("Przygotowałem cofnięcie ostatniej poprawki w "+path+". Sprawdź różnice i zatwierdź zapis. Niczego jeszcze nie zmieniłem.")
            except (ValueError,OSError,UnicodeError) as e:
                return self.result("Nie cofnąłem poprawki: "+str(e)[:250])
        import source_evidence050
        if source_evidence050.requested(text):
            try:answer=source_evidence050.evidence(self.s)
            except (ValueError,OSError,UnicodeError) as e:answer="Nie mogę potwierdzić różnicy: "+str(e)[:250]
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        name=natural_chat.named(text)
        if name:
            with self.db:self.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES('assistant_name',?)",(name,))
            return self.result("Od teraz mam na imię "+name+".")
        if natural_chat.identity_question(text):return self.result("Mam na imię "+self.assistant_name()+".")
        import error_locations060
        error_phrase=error_locations060.request(text)
        error_index=error_locations060.selection(text)
        if error_phrase is not None or error_index is not None:
            try:
                answer,detail=error_locations060.find(self.s.w,self.project_key(),error_phrase) if error_phrase is not None else error_locations060.show(self.s.w,self.project_key(),a,error_index)
            except (OSError,ValueError,TypeError,UnicodeError):answer,detail="Nie potwierdziłem odczytu wybranego projektu.",None
            return self.result(answer,anchor=detail or {"kind":"project_read"})
        import project_context059
        local_read = project_context059.reply(self, text, a)
        if local_read is not None:
            return local_read
        project_command=project_read.command(text)
        if project_command:
            try:answer=project_read.run(self.s.w,*project_command)
            except (ValueError,OSError,UnicodeError) as e:answer="Nie udało się odczytać projektu: "+str(e)[:250]+"."
            return self.result(answer,anchor={"kind":"project_read","project":self.project_key()})
        import workshop_generator066
        generator=workshop_generator066.request(text)
        if generator:return self.result(workshop_generator066.check(self.s.repo,generator))
        import github_readiness053
        if github_readiness053.request(text):return self.result(github_readiness053.report(self.s.repo))
        capability=capabilities.kind(text)
        if capability:
            model=self.s.agent.model
            engine="offline" if not getattr(model,"text_available",True) else "configured"
            if capability=="engine" and engine=="configured" and hasattr(model,"is_ready"):
                engine="ready" if model.is_ready() else "offline"
            return self.result(capabilities.answer(capability,engine,preview_mode(),self.s.repo is not None,self.auto_enabled(),managed=getattr(model,"managed_coder",False)))
        import named_link055
        named=named_link055.request(text)
        if named is not None:
            target,message=named_link055.choose(a,named)
            if target is None:return self.result(message,anchor=a if isinstance(a,dict) and a.get("kind") in ("web","search") else None)
            try:
                web=public_web.read_url(target)
                return self.result(public_web.format_result(web),anchor=page_evidence.anchor(web,direct=True))
            except (ValueError,OSError,TimeoutError,http.client.HTTPException):
                return self.result("Nie udało się odczytać wybranego linku. Zachowałem poprzednią listę.",anchor=a)
        import docs_lookup059
        docs_request=docs_lookup059.request(text)
        if docs_request is not None:
            answer,links,sources=docs_lookup059.run(docs_request,progress=progress,preview=preview)
            import research_more054
            return self.result(answer,anchor=research_more054.anchor(docs_request.query,links,sources))
        import research_addsource067
        addsource067=research_addsource067.request(text)
        if addsource067 is not None:
            answer,kept=research_addsource067.run(a,addsource067,progress,preview)
            return self.result(answer,anchor=kept)
        import direct_compare055,direct_proof068
        if direct_proof068.requested(text):
            answer,kept=direct_proof068.retry(a,progress,preview)
            return self.result(answer,anchor=kept)
        direct=direct_compare055.requested(text)
        if direct is not None:
            u,v,q=direct
            if not u:return self.result("Podaj dwa różne publiczne adresy HTTPS i temat porównania.")
            answer,kept=direct_proof068.run(u,v,q,progress,preview)
            return self.result(answer,anchor=kept)
        import web_table_export055
        table_index=web_table_export055.requested(text)
        if table_index is not None:
            data=web_table_export055.data(a,table_index)
            if not data:return self.result("Najpierw odczytaj publiczną stronę i wybierz zachowaną tabelę 1 lub 2.")
            return self.result("Przygotowałem lokalny CSV zapisanej tabeli. Komórki zaczynające się od znaków formuł zabezpieczyłem jako tekst. To tylko zachowane wiersze.",anchor={**a,"table_export_index":table_index})
        import web_tables055
        if web_tables055.requested(text):
            return self.result(web_tables055.result(a),anchor=a if isinstance(a,dict) and a.get("kind")=="web" else None)
        import site_compare067
        site_compare=site_compare067.request(text)
        if site_compare is not None:
            answer,kept=site_compare067.run(site_compare,progress,preview)
            return self.result(answer,anchor=kept)
        import site_question066
        site_question=None if natural_chat.writing(text) or natural_chat.writing_followup(text,a) else site_question066.request(text)
        if site_question is not None:
            answer,evidence=site_question066.run(site_question,progress,preview)
            return self.result(answer,anchor=evidence)
        import site_explore065
        explore065=site_explore065.request(text)
        if explore065 is not None:
            answer,evidence=site_explore065.run(a,explore065,progress=progress,preview=preview)
            return self.result(answer,anchor=evidence if evidence is not None else a)
        import site_research055
        site_request=site_research055.request(text)
        if site_request is not None:
            site,q=site_request
            if not site:return self.result("Podaj jedną publiczną domenę i bezpieczne hasło wyszukiwania.")
            answer,links,sources=site_research055.run(site,q,progress=progress,preview=preview)
            return self.result(answer,anchor=site_research055.anchor(site,q,links,sources))
        import research_export054
        if research_export054.requested(text):
            kept=research_export054.marked(a,text)
            manifest=research_export054.report(kept)
            if not manifest:return self.result("Najpierw wykonaj publiczny research z potwierdzonymi odczytami.")
            return self.result("Przygotowałem lokalny raport odczytanych źródeł. Zapisz TXT poniżej. Nie pobierałem stron ponownie.",anchor=kept)
        import research_bundle054
        if research_bundle054.requested(text):
            answer,kept=research_bundle054.combine(a)
            return self.result(answer,anchor=kept)
        import research_more054,research_independent068
        if research_independent068.requested(text):
            answer,kept=research_independent068.run(a,progress,preview)
            return self.result(answer,anchor=kept)
        import research_platform064
        platform=research_platform064.request(text,a)
        if platform is not None:
            answer,evidence=research_platform064.run(platform,progress=progress,preview=preview)
            return self.result(answer,anchor=evidence if evidence is not None else a)
        import research_conflicts066
        conflict066=research_conflicts066.request(text)
        if conflict066 is not None:
            answer,evidence=research_conflicts066.run(a,conflict066)
            if evidence is None and isinstance(a,dict):evidence={k:v for k,v in a.items() if k not in ("verification_claim066","research_export")}
            return self.result(answer,anchor=evidence)
        import research_followanswer065
        followanswer065=research_followanswer065.request(text,a)
        if followanswer065 is not None:
            return self.result(research_followanswer065.answer(a,followanswer065),anchor=a if isinstance(a,dict) and a.get("kind")=="research" else None)
        # Independent public goals never inherit a previous unrelated source anchor
        # when their own runner returns no evidence. Continuations below keep their scope.
        import table_research065
        tables065=table_research065.request(text)
        if tables065 is not None:
            answer,evidence=table_research065.run(tables065,progress=progress,preview=preview)
            return self.result(answer,anchor=evidence)
        import research_investigation065
        investigation065=research_investigation065.request(text)
        if investigation065 is not None:
            answer,evidence=research_investigation065.run(investigation065,progress=progress,preview=preview)
            return self.result(answer,anchor=evidence)
        import research_matrix066
        followmatrix067=research_matrix066.follow(text,a)
        if followmatrix067 is not None:
            answer,evidence=research_matrix066.run(followmatrix067,progress=progress,preview=preview,prior=a)
            return self.result(answer,anchor=evidence if evidence is not None else a)
        naturalmatrix066=research_matrix066.request(text)
        if naturalmatrix066 is not None:
            answer,evidence=research_matrix066.run(naturalmatrix066,progress=progress,preview=preview)
            return self.result(answer,anchor=evidence)
        import research_adaptive064
        adaptive=research_adaptive064.request(text)
        if adaptive is not None:
            answer,evidence=research_adaptive064.run(adaptive,progress=progress,preview=preview)
            return self.result(answer,anchor=evidence)
        import research_multifacet063
        multi063=research_multifacet063.request(text)
        if multi063 is not None:
            answer,evidence=research_multifacet063.run(multi063,progress=progress,preview=preview)
            return self.result(answer,anchor=evidence)
        import research_pair062
        pair062=research_pair062.request(text)
        if pair062 is not None:
            answer,evidence=research_pair062.run(pair062,progress=progress,preview=preview)
            return self.result(answer,anchor=evidence)
        import research_measure067
        measure067=research_measure067.request(text,a)
        if measure067 is not None:return self.result(research_measure067.answer(a,measure067),anchor=a)
        import research_pair_ram063
        if research_pair_ram063.request(text,a):
            return self.result(research_pair_ram063.answer(a),anchor=a)
        import research_pair_follow062
        pairfacet=research_pair_follow062.request(text,a)
        if pairfacet is not None:
            plan=research_pair_follow062.plan(a,pairfacet)
            if plan is None:return self.result(research_pair_follow062.HOLD,anchor=a)
            answer,evidence=research_pair062.run(plan,progress=progress,preview=preview)
            return self.result(answer,anchor=evidence if evidence is not None else a)
        import research_refine061
        aspect=research_refine061.request(text)
        if aspect is not None and isinstance(a,dict) and a.get("kind") in ("research","search"):
            refined=research_refine061.plan(a,aspect)
            if refined is None:return self.result(research_refine061.HOLD,anchor=a)
            import research_facetmemory068
            reused=research_facetmemory068.restore(a,refined)
            if reused is not None:return self.result(reused[0],anchor=reused[1])
            import research_linkfacet067
            linked,linked_anchor,attempted=research_linkfacet067.run(a,refined,aspect,progress,preview)
            if linked is not None:return self.result(linked,anchor=research_facetmemory068.carry(a,linked_anchor,refined))
            root,q,site=refined
            if site:
                answer,links,sources=site_research055.run(site,q,progress=progress,preview=preview)
                evidence=site_research055.anchor(site,q,links,sources) if links else a
            else:
                answer,links,sources=research.run(q,q,progress=progress,preview=preview,exclude=attempted)
                evidence=research_more054.anchor(q,links,sources) if links else a
            if links:
                evidence["research_topic061"]=root
                evidence=research_facetmemory068.carry(a,evidence,refined)
            return self.result(answer,anchor=evidence)
        if research_more054.requested(text):
            prior=research_more054.saved(a)
            if prior is None:return self.result("Najpierw zadaj pytanie wymagające publicznego wyszukiwania.")
            q,rounds,known=prior
            if a.get("research_direct") is not None:
                return self.result("W tym porównaniu odczytałem tylko wskazane adresy. Podaj dwa nowe adresy albo rozpocznij nowe wyszukiwanie.",anchor=a)
            site=a.get("research_site")
            if site is not None:
                try:site=site_research055.host(site)
                except (ValueError,TypeError):return self.result("Nie potwierdziłem zakresu ostatniego researchu.")
                if rounds>=research_more054.MAX_ROUNDS:return self.result("Wykonałem już trzy ograniczone rundy tego researchu. Zadaj nowe pytanie.",anchor=research_refine061.carry(a,site_research055.anchor(site,q,[],[],known,rounds,a.get("research_all",[]))))
                try:answer,links,sources=site_research055.run(site,q,progress=progress,preview=preview,exclude=known)
                except (ValueError,TypeError):return self.result("Nie potwierdziłem zakresu ostatniego researchu.")
                return self.result(answer,anchor=research_refine061.carry(a,site_research055.anchor(site,q,links,sources,known,rounds+1,a.get("research_all",[]))))
            import research_more_scope069
            if research_more_scope069.requested(a):
                answer,kept=research_more_scope069.run(a,prior,progress,preview)
                return self.result(answer,anchor=kept)
            import research_more_verified069
            if research_more_verified069.requested(a):
                answer,kept=research_more_verified069.run(a,prior,progress,preview)
                return self.result(answer,anchor=kept)
            if rounds>=research_more054.MAX_ROUNDS:return self.result("Wykonałem już trzy ograniczone rundy tego researchu. Zadaj nowe, dokładniejsze pytanie.",anchor=research_refine061.carry(a,research_more054.anchor(q,[],[],known,rounds,a.get("research_all",[]))))
            answer,links,sources=research.run(q,q,progress=progress,preview=preview,exclude=known)
            return self.result(answer,anchor=research_refine061.carry(a,research_more054.anchor(q,links,sources,known,rounds+1,a.get("research_all",[]))))
        import source_switch058
        switch=source_switch058.request(text)
        if switch is not None:
            q=source_switch058.query(a)
            if q is None:return self.result("Najpierw wyszukaj publiczny temat. Nie przenoszę prywatnych notatek ani innych zadań do wyszukiwarki.")
            try:
                result=source_switch058.run(switch,q)
                return self.result(web_search.format_result(result),anchor={"kind":"search","query":result["query"],"links":result["links"],"scope":switch})
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException):
                return self.result("Nie potwierdziłem wyników w nowym źródle. Zachowuję poprzednie wyszukiwanie i nie zgaduję.",anchor=a)
        import research_select059
        selected=research_select059.request(text)
        if selected is not None:
            saved=research_select059.saved(a,selected)
            if saved is None:return self.result("Wybierz od 1 do 3 różnych numerów z ostatnich publicznych wyników. Nie otwieram innych stron.",anchor=a)
            q,found=saved
            answer,links,sources=research.run(q,q,search=lambda _:found,progress=progress,preview=preview)
            return self.result(answer,anchor=research_refine061.carry(a,research_more054.anchor(q,links,sources) if links else a))
        import verify_context061
        if verify_context061.requested(text):
            mode,value=verify_context061.plan(a if immediate_prior else None,immediate_prior)
            if mode=="hold":
                return self.result("Podaj konkretny publiczny temat lub adres do sprawdzenia. Nie wysyłam prywatnego kontekstu ani nie zmieniam zakresu wcześniejszych źródeł.",anchor=a if immediate_prior else None)
            if mode=="saved":
                q,found=value
                answer,links,sources=research.run(q,q,search=lambda _:found,progress=progress,preview=preview)
                return self.result(answer,anchor=research_refine061.carry(a,research_more054.anchor(q,links,sources) if links else a))
            if mode=="fresh":
                q=value
                answer,links,sources=research.run(q,q,progress=progress,preview=preview)
                return self.result(answer,anchor=research_refine061.carry(a,research_more054.anchor(q,links,sources) if links else a))
            # Exact public page route remains unchanged, including URL validation.
            if mode=="page":
                text="Sprawdź w internecie"
        import research_follow054
        if research_follow054.requested(text):
            saved=research_follow054.saved(a)
            if saved is None:return self.result("Najpierw wyszukaj publiczne informacje, a potem poproś o przeczytanie wyników.")
            q,found=saved
            answer,links,sources=research.run(q,q,search=lambda _:found,progress=progress,preview=preview)
            return self.result(answer,anchor=research_refine061.carry(a,research_more054.anchor(q,links,sources) if links else a))
        import research_compare053
        compare_request=research_compare053.request(text)
        if compare_request is not None:
            return self.result(research_compare053.result(a,compare_request),anchor=a if isinstance(a,dict) and a.get("kind")=="research" else None)
        import research_drift067
        drift067=research_drift067.request(text)
        if drift067 is not None:
            answer,kept=research_drift067.run(a,drift067,progress,preview)
            return self.result(answer,anchor=kept)
        import research_refresh054
        refresh_index=research_refresh054.request(text)
        if refresh_index is not None:
            if progress:progress("Odczytuję ponownie wskazane źródło…")
            answer,kept=research_refresh054.run(a,refresh_index)
            return self.result(answer,anchor=kept)
        import source_document066
        doc_request=source_document066.request(text)
        if doc_request is not None:
            answer,kept=source_document066.run(a,doc_request,progress,preview)
            return self.result(answer,anchor=kept)
        doc_query=source_document066.follow(text)
        if doc_query is not None:return self.result(source_document066.lines(a,doc_query),anchor=a if isinstance(a,dict) and (a.get("plain_document066") or a.get("html_document068") or a.get("json_document069")) else None)
        import research_source052
        source_request=research_source052.request(text)
        if source_request is not None:
            answer=research_source052.result(a,*source_request)
            return self.result(answer,anchor=a if isinstance(a,dict) and a.get("kind")=="research" else None)
        local_query=page_evidence.history_command(text)
        if local_query is not None:
            answer,links=page_evidence.history_search(self.saved_web_sources(),local_query)
            return self.result(answer,anchor={"kind":"history_search","sources":links})
        query=page_evidence.command(text)
        if query is not None:
            try:answer=page_evidence.result(a,query)
            except (ValueError,TypeError,KeyError):answer="Nie ma prawidłowego zapisanego odczytu strony."
            retained=a if isinstance(a,dict) and a.get("kind")=="web" else None
            return self.result(answer,anchor=retained)
        import feed_research067
        feed_topic067=feed_research067.request(text)
        if feed_topic067 is not None:
            answer,kept=feed_research067.run(a,feed_topic067,progress,preview)
            return self.result(answer,anchor=kept)
        import public_feed058
        feed=public_feed058.request(text)
        if feed is not None:
            try:result=public_feed058.fetch(feed)
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException,public_feed058.ET.ParseError):return self.result("Nie potwierdziłem publicznego kanału RSS/Atom. Podaj publiczny adres HTTPS kanału bez danych dostępowych; nie zgaduję wpisów.")
            return self.result(web_search.format_result(result),anchor={"kind":"search","query":result["query"],"links":result["links"],"scope":"feed"})
        import imgw_weather057
        station=imgw_weather057.request(text)
        if station is not None:
            try:answer,url=imgw_weather057.run(station)
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException,ArithmeticError):return self.result("Nie potwierdziłem aktualnego odczytu stacji IMGW. Nie zgaduję pogody.")
            return self.result(answer,anchor={"kind":"search","query":station,"links":[{"label":"Pomiar IMGW", "url":url,"snippet":""}],"scope":"imgw"})
        import nbp_rate057
        rate=nbp_rate057.request(text)
        if rate is not None:
            try:answer,url=nbp_rate057.run(*rate)
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException,ArithmeticError):return self.result("Nie potwierdziłem kursu średniego NBP tabeli A dla tej waluty. Nie zgaduję kursu.")
            return self.result(answer,anchor={"kind":"search","query":rate[0],"links":[{"label":"Kurs NBP", "url":url,"snippet":""}],"scope":"nbp"})
        import crossref057
        paper=crossref057.request(text)
        if paper is not None:
            try:result=crossref057.search(paper)
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException):return self.result("Nie potwierdziłem publicznych metadanych publikacji. Nie zgaduję wyników.")
            return self.result(web_search.format_result(result),anchor={"kind":"search","query":result["query"],"links":result["links"],"scope":"crossref"})
        import github_candidates062
        candidates=github_candidates062.request(text)
        if candidates is not None:
            answer,evidence=github_candidates062.run(candidates)
            return self.result(answer,anchor=evidence)
        import github_overview061
        overview=github_overview061.request(text)
        if overview is not None:
            try: answer,evidence=github_overview061.run(overview,a)
            except (OSError,ValueError,TypeError,KeyError,AttributeError,TimeoutError,http.client.HTTPException):
                return self.result(github_overview061.BAD)
            return self.result(answer,anchor=evidence)
        import github_file058
        if github_file058.next_requested(text):
            target=github_file058.next_range(a)
            if target is None:return self.result("Najpierw odczytaj zakres publicznego kodu z repozytorium. Nie zgaduję pliku.")
            if not target:return self.result("Dotarłem do końca potwierdzonego pliku.",anchor=a)
            try:answer,read_anchor=github_file058.run_detail(*target)
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException):return self.result("Nie potwierdziłem kolejnych wierszy tej samej wersji pliku. Zadaj ponownie jawne polecenie odczytu, jeśli kod się zmienił.",anchor=a)
            return self.result(answer,anchor=read_anchor)
        public_file=github_file058.request(text)
        if public_file is not None:
            try:answer,read_anchor=github_file058.run_detail(*public_file)
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException):answer="Nie potwierdziłem publicznego odczytu kodu. Podaj plik tekstowy do 128 KiB i zakres maks. 20 wierszy; nie pobieram go do projektu.";read_anchor={"kind":"project_read","project":self.project_key()}
            return self.result(answer,anchor=read_anchor)
        import github_tree058
        tree_request=github_tree058.request(text)
        if tree_request is not None:
            try:return self.result(github_tree058.run(*tree_request))
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException):return self.result("Nie potwierdziłem publicznej zawartości katalogu repozytorium. Nie pobieram plików ani nie zgaduję.")
        import github_commits057
        commits=github_commits057.request(text)
        if commits is not None:
            try:result=github_commits057.run(*commits)
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException):return self.result("Nie potwierdziłem publicznych commitów wskazanego repozytorium lub gałęzi. Nie zgaduję zmian.")
            return self.result(web_search.format_result(result),anchor={"kind":"search","query":result["query"],"links":result["links"],"scope":"commits"})
        import npm_info059
        package=npm_info059.request(text)
        if package is not None:
            try:result=npm_info059.run(package)
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException):return self.result("Nie potwierdziłem publicznych metadanych npm. Nie zgaduję wersji ani nie instaluję pakietu.")
            return self.result(web_search.format_result(result),anchor={"kind":"search","query":result["query"],"links":result["links"],"scope":"npm"})
        import pypi_compat063
        compat=pypi_compat063.request(text)
        if compat is not None:
            return pypi_compat063.handle(self,compat)
        import pypi_info059
        package=pypi_info059.request(text)
        if package is not None:
            try:result=pypi_info059.run(package)
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException):return self.result("Nie potwierdziłem publicznych metadanych PyPI. Nie zgaduję wersji ani nie instaluję pakietu.")
            return self.result(web_search.format_result(result),anchor={"kind":"search","query":result["query"],"links":result["links"],"scope":"pypi"})
        import github_compare059
        comparison=github_compare059.request(text)
        if comparison is not None:
            try:result=github_compare059.run(*comparison)
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException):return self.result("Nie potwierdziłem publicznego porównania. Podaj dwa pełne identyfikatory SHA; duże odpowiedzi pomijam.")
            return self.result(web_search.format_result(result),anchor={"kind":"search","query":result["query"],"links":result["links"],"scope":"compare"})
        import github_languages059
        languages=github_languages059.request(text)
        if languages is not None:
            try:result=github_languages059.run(languages)
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException):return self.result("Nie potwierdziłem publicznych statystyk języków. Nie zgaduję składu repozytorium.")
            return self.result(web_search.format_result(result),anchor={"kind":"search","query":result["query"],"links":result["links"],"scope":"languages"})
        import github_license057
        license=github_license057.request(text)
        if license is not None:
            try:result=github_license057.run(license)
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException):return self.result("Nie potwierdziłem publicznych metadanych licencji. Nie oznacza to braku licencji.")
            return self.result(web_search.format_result(result),anchor={"kind":"search","query":result["query"],"links":result["links"],"scope":"license"})
        import github_release056
        release=github_release056.request(text)
        if release is not None:
            try:result=github_release056.run(release)
            except (OSError,ValueError,TypeError,AttributeError,TimeoutError,http.client.HTTPException):return self.result("Nie potwierdziłem publicznego stabilnego wydania. Nie pobrałem plików.")
            return self.result(web_search.format_result(result),anchor={"kind":"search","query":result["query"],"links":result["links"],"scope":"release"})
        import github_issue_detail060
        issue_detail=github_issue_detail060.request(text)
        if issue_detail is not None:
            try:answer,detail=github_issue_detail060.run(issue_detail,a)
            except (OSError,ValueError,TypeError,KeyError,AttributeError,TimeoutError,http.client.HTTPException):return self.result(github_issue_detail060.BAD)
            return self.result(answer,anchor=detail)
        import github_issues056
        issues=github_issues056.request(text)
        if issues is not None:
            try:result=github_issues056.run(*issues)
            except (OSError,ValueError,TypeError,TimeoutError,http.client.HTTPException):return self.result("Nie potwierdziłem publicznych zgłoszeń w podanym repozytorium. Użyj zwykłego hasła bez prywatnych danych i operatorów.")
            return self.result(web_search.format_result(result),anchor={"kind":"search","query":result["query"],"links":result["links"],"scope":"issues"})
        import package_registry056
        pkg=package_registry056.request(text)
        if pkg is not None:
            try:answer,url=package_registry056.run(*pkg)
            except (OSError,ValueError,TypeError,TimeoutError,http.client.HTTPException):return self.result("Nie potwierdziłem danych pakietu w publicznym rejestrze. Niczego nie instalowałem.")
            return self.result(answer,anchor={"kind":"search","query":pkg[1],"links":[{"url":url,"label":pkg[1],"snippet":""}],"scope":"package_registry"})
        import ambient_pbr066
        ambient=ambient_pbr066.request(text)
        if ambient is not None:
            return ambient_pbr066.handle(self,ambient)
        import commons_images059
        commons=commons_images059.request(text)
        if commons is not None:
            return self.result("W tej wersji wstrzymałem automatyczne metadane obrazów Wikimedia Commons. Możesz otworzyć publiczną stronę w przeglądarce WWW. Nie wysłałem zapytania ani nie pobrałem obrazów.")
        if web_search.ambiguous_source(text):return self.result("Wybierz jedno źródło: publiczne repozytoria GitHub, Wikipedia, Stack Overflow albo ogólne wyszukiwanie.")
        # A plain creative-text request is never an implicit web search.
        if natural_chat.writing(text) or natural_chat.writing_followup(text,a):return self.conversation_result069(writing=True)
        import research_claim065
        claim065=research_claim065.request(text)
        if claim065 is None and intent(text)=="chat" and not symptom(text) and not follow and not clarify_local:
            import research_claim_natural067
            claim065=research_claim_natural067.request(text)
        if claim065 is not None:
            answer,evidence=research_claim065.run(claim065,progress=progress,preview=preview)
            return self.result(answer,anchor=evidence)
        explicit_research=research.explicit_read_query(text)
        if explicit_research is not None:
            if not explicit_research:return self.result("Podaj publiczny temat bez prywatnych danych i ścieżek plików.")
            import goal_public_research068
            answer,kept=goal_public_research068.run(text,explicit_research,"explicit",a,progress=progress,preview=preview)
            return self.result(answer,anchor=kept)
        specialized=web_search.specialized_query(text)
        if specialized:
            if len(specialized[1])<2:return self.result("Co mam wyszukać w tym źródle?")
            try:
                result=web_search.specialized(*specialized)
                return self.result(web_search.format_result(result),anchor={"kind":"search","query":result["query"],"links":result["links"],"scope":specialized[0]})
            except (ValueError,OSError,TimeoutError,http.client.HTTPException) as e:
                return self.result("Nie udało się wyszukać w tym źródle: "+str(e)[:250]+". Nie będę zgadywać.")
        website="read" if web_search.query_from_text(text) is not None else public_web.wants_web(text)
        if website=="help":return self.result("Mogę odczytywać publiczne strony oraz wyszukiwać w Wikipedii, publicznych repozytoriach GitHub i pytaniach Stack Overflow. Ogólne wyszukiwanie korzysta z publicznych wyników DuckDuckGo bez logowania. Jeśli jest niedostępne, jawnie ograniczam wyniki do Wikipedii lub publicznych repozytoriów GitHub. Po odczycie strony napisz np. „znajdź na tej stronie cennik”. Nie sprawdziłem teraz połączenia.")
        if website=="navigate":
            index=public_web.selection(text)
            if not isinstance(a,dict) or a.get("kind") not in ("web","search") or not 1<=index<=len(a.get("links",[])):
                return self.result("Najpierw odczytaj publiczną stronę i wybierz numer z jej listy linków.")
            target=a["links"][index-1]["url"]
            try:
                host,_=public_web.validate(target)
                if a.get("kind")=="web" and host.removeprefix("www.")!=a.get("host","").removeprefix("www."):raise ValueError("Inna domena.")
                web=public_web.read_url(target)
                return self.result(public_web.format_result(web),anchor=page_evidence.anchor(web,direct=True))
            except (ValueError,OSError,TimeoutError,http.client.HTTPException) as e:
                return self.result("Nie udało się otworzyć linku: "+str(e)[:250]+".",anchor=a)
        if website=="read":
            if len(public_web.domains(text))>1:return self.result("Podaj jeden adres strony do odczytu.")
            host=public_web.domain(text)
            q=web_search.query_from_text(text)
            if host is None and q is not None:
                if not q and immediate_prior and isinstance(a,dict) and a.get("kind")=="search":
                    import source_switch058
                    candidate=source_switch058.query(a)
                    q=candidate if candidate and research.explicit_read_query("Przeszukaj internet "+candidate) else ""
                if not q and (not isinstance(a,dict) or a.get("kind") not in ("web","search")):
                    prior=immediate_prior
                    if prior and (not isinstance(a,dict) or a.get("kind")!="calc065") and chat_calculator065.request(prior,None) is None and not public_web.domain(prior) and not natural_chat.writing(prior) and not symptom(prior) and web_search.query_from_text(prior) is None and intent(prior)=="chat" and research.explicit_read_query("Przeszukaj internet "+prior):q=prior
                if q:
                    try:
                        result=web_search.search(q)
                        return self.result(web_search.format_result(result),anchor={"kind":"search","query":result["query"],"links":result["links"]})
                    except (ValueError,OSError,TimeoutError,http.client.HTTPException) as e:return self.result("Nie udało się wyszukać informacji: "+str(e)[:250]+". Nie będę zgadywać. Możesz spróbować jawnie „wyszukaj w Wikipedii ...” lub „wyszukaj w GitHubie ...”.")
            if host is None and immediate_prior and isinstance(a,dict) and a.get("kind")=="web":host=a.get("host")
            if host is None:
                # A follow-up may refer only to the user's immediately previous question, never assistant output.
                prior=immediate_prior
                if public_web.wants_web(prior)=="read":host=public_web.domain(prior)
            if not host:return self.result("Podaj adres publicznej strony do odczytu albo hasło do wyszukania, np. „znajdź w internecie dokumentację Python”.")
            if not public_web.DOMAIN.fullmatch(host):return self.result("Nieprawidłowy adres strony.")
            try:
                target=public_web.explicit_url(text)
                if target is None and public_web.domain(text) is None and isinstance(a,dict) and a.get("kind")=="web":target=a.get("url")
                web=public_web.read_url(target) if target else public_web.read_site(host)
                return self.result(public_web.format_result(web),anchor=page_evidence.anchor(web,direct=True))
            except (ValueError,OSError,TimeoutError,http.client.HTTPException) as e:
                return self.result("Nie udało się odczytać "+host+": "+str(e)[:250]+". Nie będę zgadywać treści.",anchor={"kind":"web","host":host})
        learned_scope=intent_scope069.suggest(self,text)
        if learned_scope is not None:return learned_scope
        learned_slot=intent_slot069.suggest(self,text)
        if learned_slot is not None:return learned_slot
        learned_intent=intent_corrections066.lookup(self,text)
        if learned_intent is not None:
            return self.result(learned_intent,anchor={"kind":"local_chat_history"})
        import current_research066
        current_query=current_research066.request(text) if intent(text)=="chat" and not symptom(text) and not follow and not clarify_local else None
        if current_query is not None:
            import goal_public_research068
            answer,kept=goal_public_research068.run(text,current_query,"current",a,progress=progress,preview=preview)
            return self.result(answer,anchor=kept)
        explicit=grounded_evidence.explicit_question(text)
        if explicit is not None:return self.grounded(text,a,explicit)
        if isinstance(a,dict) and a.get("kind") in ("web","grounded") and re.match(r"^(?:ile|czy|a bez|co wynika|jak\s+to)\b",folded(text)):
            return self.grounded(text,a,None)
        import research_twoquestions069
        twoquestions=research_twoquestions069.request(text) if intent(text)=="chat" and not symptom(text) and not follow and not clarify_local else None
        if twoquestions is not None and (research.new_topic(text) or not isinstance(a,dict) or a.get("kind") not in ("patch","material","writing","project_read")):
            answer,kept=research_twoquestions069.run(twoquestions,progress,preview)
            return self.result(answer,anchor=kept)
        research_query=research.query(text) if intent(text)=="chat" and not symptom(text) and not follow and not clarify_local else None
        if research_query is not None and (research.new_topic(text) or not isinstance(a,dict) or a.get("kind") not in ("patch","material","writing","project_read")):
            from turn_ceiling071 import permits,Effect
            if not permits(Effect.PUBLIC_READ):return self.conversation_result069()
            import goal_public_research068
            answer,kept=goal_public_research068.run(text,research_query,"natural",a,progress=progress,preview=preview)
            return self.result(answer,anchor=kept)
        if follow=="resume_patch":
            saved=self.drafts.load()
            if not saved:return self.result("Nie ma zapisanej poprawki do wznowienia.")
            return self.continue_patch(saved[0])
        if follow=="repair_check":return self.continue_patch(a)
        if follow=="explain_patch" and isinstance(a,dict) and a.get("kind")=="patch":return self.continue_patch(a,True)
        if follow=="material_size" and (not isinstance(a,dict) or a.get("kind")!="material"):
            return self.result("Który materiał mam wygenerować w tej rozdzielczości?")
        if next_step_question(text):
            if photo_chat059.checked(a):
                return self.result(photo_chat059.NEXT_STEP)
            prior=next((x["content"] for x in reversed(previous) if x["role"]=="user"),"")
            if self.flow and self.flow.get("run_id"):return self.result("Zdjęcie lub model jest w trakcie wykonywania. Poczekaj na wynik.")
            if self.flow and self.flow.get("plan_id") and self.s.repo:
                plan=self.s.repo.plans.get(self.flow["plan_id"])
                if plan:
                    guidance="Kliknij zatwierdzenie pod wiadomością. To uruchomi generator." if plan.kind=="dispatch" else "Kliknij zatwierdzenie pod wiadomością, a potem zatwierdź uruchomienie generatora."
                    return self.result(guidance,plan=self.s.repo.describe(plan))
            if explicit_creative(prior) in ("image","image_real"):
                fixed,_=photo_prompt(prior)
                if self.s.repo is None:return self.result("Do zdjęcia nie potrzebujesz folderu. Połącz GitHub, a potem ponów prośbę.")
                return self.result("Do zdjęcia nie potrzebujesz folderu projektu. Wpisz ponownie: "+fixed+". Następnie zatwierdź zadanie przyciskiem.")
        import godot_node_repair067,animation_name_goal068
        import mouse_filter_goal069,android_theme_goal069,android_id_goal069,java_import_group069,esm_link_goal069,js_numeric_goal069,mutable_default_goal069,cwd_path_goal069,type_cycle_goal069,godot_start_goal069,android_activity_goal069
        tool="material" if follow=="material_size" else "diagnosis" if godot_node_repair067.request(text) or animation_name_goal068.request(text) or mouse_filter_goal069.request(text) or android_theme_goal069.request(text) or android_id_goal069.request(text) or java_import_group069.request(text) or esm_link_goal069.request(text) or js_numeric_goal069.request(text) or mutable_default_goal069.request(text) or cwd_path_goal069.request(text) or type_cycle_goal069.request(text) or godot_start_goal069.request(text) or android_activity_goal069.request(text) else intent(text)
        if tool=="photo_clarify":return self.result("Chcesz wygenerować nowy obraz czy pokazać zrzut rzeczywistego błędu?")
        if tool=="confirm_hint":
            from turn_ceiling071 import permits,Effect,MESSAGE
            if not permits(Effect.REMOTE) and self.flow and self.flow.get("plan_id"):return self.result(MESSAGE)
            if self.flow and self.flow.get("plan_id") and self.s.repo:
                plan=self.s.repo.plans.get(self.flow["plan_id"])
                if plan:return self.result("Potwierdź dokładne zadanie przyciskiem w rozmowie.",plan=self.s.repo.describe(plan))
            return self.result("Nie ma zadania do zatwierdzenia.")
        if tool=="status":return self.poll(explicit=True)
        if tool=="model3d":
            from template_preset import parse, size_note, needs_size_help, SIZE_HELP
            preset=parse(text)
            if preset is not None:
                import preset_local066
                if not preset_local066.explicit_render(text):
                    return preset_local066.present(self,preset,"Prosty model 3D "+size_note(text)+".")
                from creative_intent import local_only
                from turn_ceiling071 import permits,Effect
                if self.s.repo is None or local_only(text) or not permits(Effect.REMOTE):
                    import local_blender059
                    return local_blender059.plan(self, preset, "Prosty model 3D "+size_note(text)+".")
                self.ensure_remote_available()
                self.s.creative.prepare(preset)
                return self.stage(tool,preset,"Prosty model 3D "+size_note(text)+". ")
            if needs_size_help(text):return self.result(SIZE_HELP)
            # No independently validated preset reached this branch. Ask only
            # when the actual request does not explicitly establish a 3D goal.
            if explicit_creative(text)=="model3d":
                return self.result(unfulfilled_goal073.NOTICE,anchor=unfulfilled_goal073.mark(self.project_key(),text))
            return self.result(unfulfilled_goal073.ADVISORY_KIND)
        if tool in ("programming","diagnosis"):
            from offline_checks import try_offline,request_kind
            if self.s.w.pending or self.s.w.groups:return self.result("Najpierw zapisz lub odrzuć poprzednią propozycję.",anchor=a if isinstance(a,dict) and a.get("kind")=="patch" else None)
            if request_kind(text):
                quick=try_offline(self.s.agent,text)
                if quick is not None:
                    answer,detail=quick
                    if "pokaz popraw" in folded(text):
                        import difflib
                        p=self.s.w.pending[detail["proposal"]];old=self.s.w.read(p["path"])
                        diff="".join(difflib.unified_diff(old.splitlines(True),p["text"].splitlines(True),fromfile="przed",tofile="po"))
                        if len(diff)<=1200:answer+="\n"+diff
                    return self.result(answer,diagnosis=detail,diagnosis_details=answer,anchor=self.diagnosis_anchor(detail))
        if tool in ("diagnosis","programming"):
            node_repair=godot_node_repair067.handle(self,text)
            if node_repair is not None:return self.result(node_repair)
            animation_repair=animation_name_goal068.handle(self,text)
            if animation_repair is not None:return self.result(animation_repair)
        if android_activity_goal069.request(text):
            activity_repair=android_activity_goal069.handle(self,text)
            if activity_repair is not None:return self.result(activity_repair)
        if godot_start_goal069.request(text):
            godot_start=godot_start_goal069.handle(self,text)
            if godot_start is not None:return self.result(godot_start)
        if type_cycle_goal069.request(text):
            type_cycle=type_cycle_goal069.handle(self,text)
            if type_cycle is not None:return self.result(type_cycle)
        if cwd_path_goal069.request(text):
            cwd_repair=cwd_path_goal069.handle(self,text)
            if cwd_repair is not None:return self.result(cwd_repair)
        if mutable_default_goal069.request(text):
            mutable_repair=mutable_default_goal069.handle(self,text)
            if mutable_repair is not None:return self.result(mutable_repair)
        if js_numeric_goal069.request(text):
            js_numeric=js_numeric_goal069.handle(self,text)
            if js_numeric is not None:return self.result(js_numeric)
        if esm_link_goal069.request(text):
            esm_repair=esm_link_goal069.handle(self,text)
            if esm_repair is not None:return self.result(esm_repair)
        if java_import_group069.request(text):
            java_repair=java_import_group069.handle(self,text)
            if java_repair is not None:return self.result(java_repair)
        if android_id_goal069.request(text):
            id_repair=android_id_goal069.handle(self,text)
            if id_repair is not None:return self.result(id_repair)
        if android_theme_goal069.request(text):
            manifest_repair=android_theme_goal069.handle(self,text)
            if manifest_repair is not None:return self.result(manifest_repair)
        import godot_input_repair067
        if godot_input_repair067.request(text):return self.result(godot_input_repair067.handle(self,text))
        import godot_mask_repair067
        if godot_mask_repair067.request(text):return self.result(godot_mask_repair067.handle(self,text))
        import godot_signal_repair066
        if tool in ("diagnosis","programming"):
            signal_repair=godot_signal_repair066.handle(self,text)
            if signal_repair is not None:return self.result(signal_repair)
        import package_import_repair066
        if tool in ("diagnosis","programming") and package_import_repair066.request(text):
            repaired=package_import_repair066.handle(self)
            if repaired is not None:return self.result(repaired)
        import helper_composition066
        if tool in ("diagnosis","programming"):
            composed_repair=helper_composition066.handle(self,text)
            if composed_repair is not None:return self.result(composed_repair)
        import symptom_repair066
        if tool in ("diagnosis","programming") and symptom_repair066.request(text):
            repaired=symptom_repair066.handle(self,text)
            if isinstance(repaired,tuple):return self.result(repaired[0],anchor=repaired[1])
            if repaired is not None:return self.result(repaired)
        import config_key_goal068
        config_goal=config_key_goal068.request(self,text,tool,progress)
        if config_goal is not None:return config_goal
        import coding_goal_host068
        import diagnosis_fallback065 as fallback
        # A weak inferred diagnosis is not a new independently scoped task
        # after a verified unfinished design. Reuse existing explicit coding
        # authority, not a new phrase classifier. This runs before generic
        # inventory/diagnostic providers but after concrete local tool routes.
        weak_diagnosis=(fallback.eligible(tool,text) and not named_file(text)
            and not coding_goal_host068.ANALYZE.search(folded(text))
            and not coding_goal_host068.REPAIR.search(folded(text)))
        if weak_diagnosis and (preview_mode() or getattr(self.s.agent.model,"text_available",True) is False) and isinstance(a,dict) and unfulfilled_goal073.KEY in a:
            held=unfulfilled_goal073.review(pending_history,self.project_key(),text)
            if held is not None:return self.result(held[0],anchor=held[1])
            return self.result(conversation_failure070.UNBOUND,anchor={"kind":"interrupted_generation"})
        goal_coding=coding_goal_host068.request(self,text,tool,progress)
        if goal_coding is not None:return goal_coding
        import coding_structure068
        structural=coding_structure068.request(self,text,tool,progress)
        if structural is not None:return structural
        if preview_mode() and tool in ("programming","diagnosis") and getattr(self.s.agent.model,"managed_coder",False):return self.temporary_code(tool,text,progress)
        if fallback.eligible(tool,text) and (preview_mode() or getattr(self.s.agent.model,"text_available",True) is False):return self.result(fallback.run(self,text))
        # Match the actual late diagnosis route, not only older symptom hints.
        if self.diagnostic_route070(tool,text) and getattr(self.s.agent.model,"text_available",True) is False:return self.diagnostic_failure070(text)
        if preview_mode() and tool in ("route","programming","diagnosis","model3d"):
            return self.result("Wybrany profil jest na razie do testowania rozmowy. Do pracy z kodem i modelami 3D wybierz dotychczasowy profil.")
        if tool=="route":
            r=route(self.s.agent.model,text);tool=r["tool"]
            if tool in ("programming","diagnosis","analysis") and (self.s.w.pending or self.s.w.groups):return self.result("Najpierw zapisz lub odrzuć poprzednią propozycję.")
            if tool=="image":tool="image_real"
            if tool=="analysis":tool="programming"
            if tool=="unclear":return self.result("Doprecyzuj, jaki efekt mam przygotować.")
        if tool in ("image","image_real"):
            return photo_chat059.plan(self, text, tool)
        if tool=="material":
            k=a["material"] if follow=="material_size" else material_kind(text)
            if k not in MATERIALS.values():return self.result("Jaki materiał wybrać: cegłę, beton, drewno, kamień, asfalt, metal, tkaninę czy piasek?")
            if follow=="material_size":
                return material_chat059.generate(self, update=("resolution",str(requested_size)))
            return material_chat059.generate(self, text=text, kind=k)
        if tool=="model3d":
            # A model-selected domain cannot authorize creation or replace
            # a user-requested object with an unrelated preset.
            return self.result(unfulfilled_goal073.ADVISORY_KIND)
        if self.diagnostic_route070(tool,text):
            r,failure=self.diagnostic_attempt070(text)
            if failure is not None:return failure
            answer,detail=r
            return self.result("Znalazłem problem i przygotowałem poprawkę. Zatwierdź zmianę; projekt nie został jeszcze uruchomiony." if detail else answer,diagnosis=detail,diagnosis_details=answer,anchor=self.diagnosis_anchor(detail))
        if tool=="writing":return self.conversation_result069(writing=True)
        if tool=="programming":
            return self.direct_code_result(text)
        if getattr(self.s.agent.model,"text_available",True) is False:
            held=unfulfilled_goal073.review(pending_history,self.project_key(),text)
            if held is not None:return self.result(held[0],anchor=held[1])
        return self.conversation_result069()
    def after_execute(self,plan_id,result):
        f=self.flow
        if not f or f.get("plan_id")!=plan_id or not self.s.repo or f["repo"]!=self.s.repo.key:return None
        self.flow=None
        if "branch" in result and "commit" in result:
            try:next_plan=self.s.repo.plan_dispatch(f["workflow"],result["branch"],expected_path=f.get("workflow_path"))
            except Exception:
                return self.result("Recepta zapisana na nowej gałęzi, ale nie potwierdziłem ponownie tego samego aktywnego generatora. Nie uruchomiłem zadania; sprawdź warsztat.")
            self.flow={**f,"plan_id":next_plan.id}
            return self.result("Recepta zapisana na nowej gałęzi. Teraz zatwierdź uruchomienie generatora.",plan=self.s.repo.describe(next_plan))
        if result.get("run_id"):
            self.flow={**f,"plan_id":None,"run_id":str(result["run_id"]),"branch":result.get("branch"),"state":"queued"}
            with self.db:
                self.db.execute("INSERT OR REPLACE INTO chat_runs(repo,run_id) VALUES(?,?)",(self.s.repo.key,self.flow["run_id"]))
                self.db.execute("DELETE FROM github_dispatch_pending WHERE repo=?",(self.s.repo.key,))
            return self.result("Zlecenie przyjęte. Będę sprawdzał wynik, gdy aplikacja jest otwarta.",run_id=self.flow["run_id"])
        return self.result("GitHub nie zwrócił numeru wykonania. Szukam istniejącego zadania bez ponownego zlecenia.",recovery={"candidates":[],"paused":False})
    def discard(self,plan_id):
        if self.flow and self.flow.get("plan_id")==plan_id:self.flow=None
    def _finished(self,run_id,text,outcome,artifact=None,png=None,archive=None):
        repo=self.s.repo.key
        if artifact is None:artifact={"run_url":"https://github.com/"+repo+"/actions/runs/"+run_id,"artifacts":[]}
        # One SQLite transaction: the local validated result and completion
        # marker must persist together with removing the pending run.
        with self.db:
            if self.db.execute("SELECT 1 FROM chat_completed WHERE repo=? AND run_id=?",(repo,run_id)).fetchone():
                self.db.execute("DELETE FROM chat_runs WHERE repo=? AND run_id=?",(repo,run_id))
                return {"history":self.history()}
            message_id=self.add("assistant",text,png,artifact.get("run_url"),archive,commit=False)
            if png and not self.db.execute("SELECT png FROM chat_media WHERE message_id=?",(message_id,)).fetchone()[0]==png:
                raise ValueError("Nie potwierdzono lokalnego zapisu podglądu.")
            if archive and not self.db.execute("SELECT archive FROM chat_media WHERE message_id=?",(message_id,)).fetchone()[0]==archive:
                raise ValueError("Nie potwierdzono lokalnego zapisu modelu.")
            self.db.execute("INSERT INTO chat_completed(repo,run_id,outcome) VALUES(?,?,?)",(repo,run_id,outcome))
            self.db.execute("DELETE FROM chat_runs WHERE repo=? AND run_id=?",(repo,run_id))
        if self.flow and self.flow.get("run_id")==run_id:self.flow=None
        return {"answer":text,"history":self.history(),"proposals":self.s.proposals(),"artifacts":artifact,"recovery_done":True,
                **({"photo_image":base64.b64encode(png).decode()} if png else {}),
                **({"model_archive":base64.b64encode(archive).decode()} if archive else {})}
    def _retry_result(self,run_id,explicit,artifact=None):
        repo=self.s.repo.key
        with self.db:
            self.db.execute("UPDATE chat_runs SET attempts=attempts+1 WHERE repo=? AND run_id=?",(repo,run_id))
            row=self.db.execute("SELECT attempts FROM chat_runs WHERE repo=? AND run_id=?",(repo,run_id)).fetchone()
        tries=row[0] if row else MAX_ATTEMPTS
        if tries>=MAX_ATTEMPTS:return self._finished(run_id,"Generator zakończył pracę, ale nie udało się potwierdzić podglądu po kolejnych próbach. Wynik sprawdzisz przez link do GitHuba.","preview_unavailable",artifact)
        status="Generator zakończył pracę; ponawiam pobranie istniejącego wyniku ("+str(tries)+"/"+str(MAX_ATTEMPTS)+")."
        return {"history":self.history(),"run_id":run_id,"poll_status":status}
    def recovery_stop(self,confirmation):
        if confirmation!="TAK" or not self.s.repo:raise ValueError("Potwierdź wyłącznie zakończenie lokalnego sprawdzania.")
        self.s.repo.journal.abandon_dispatch(self.s.repo.key)
        self.flow=None
        return self.result("Zakończyłem tylko lokalne sprawdzanie. Zadanie mogło zostać uruchomione w GitHubie. Nie anulowałem go ani nie zleciłem ponownie.",recovery_done=True)
    def recovery_choose(self,run_id,confirmation):
        if confirmation!="TAK" or not self.s.repo or not isinstance(run_id,str) or not re.fullmatch(r"[1-9][0-9]{0,20}",run_id):raise ValueError("Wybierz i potwierdź konkretne wykonanie.")
        if not self.s.repo.journal.dispatch_pending(self.s.repo.key):raise ValueError("Nie ma oczekującego wykonania.")
        self.s.repo.recover_dispatch(selected=run_id)
        return self.poll(explicit=True)
    def poll(self,explicit=False):
        from turn_ceiling071 import permits,Effect,MESSAGE
        if not permits(Effect.REMOTE):return self.result(MESSAGE) if explicit else {"history":self.history(),"poll_status":MESSAGE}
        if self.s.repo is None:return self.result("Najpierw połącz repozytorium GitHub.") if explicit else {"history":self.history()}
        repo=self.s.repo.key
        saved=self.db.execute("SELECT run_id FROM chat_runs WHERE repo=?",(repo,)).fetchone()
        recovered=False
        if not saved and self.s.repo.journal.dispatch_pending(repo):
            checks=self.s.repo.journal.dispatch_checks(repo)
            if checks>=RECOVERY_CHECKS and not explicit and not self.s.repo.journal.dispatch_pending(repo)[3]:
                return {"history":self.history(),"poll_status":"Wstrzymałem automatyczne szukanie numeru. Możesz sprawdzić ręcznie.","recovery":{"candidates":[],"paused":True}}
            try:match=self.s.repo.recover_dispatch()
            except Exception:match={"run_id":None,"candidates":[]}
            rid=match["run_id"]
            if rid is None:
                checks=self.s.repo.journal.dispatch_checks(repo,increment=True)
                paused=checks>=RECOVERY_CHECKS
                status="Znaleziono kilka zgodnych wykonań. Wybierz właściwe." if match["candidates"] else "Odzyskuję numer wykonania. Nie zlecam ponownie; czekam na jedno zgodne wykonanie."
                if paused and not match["candidates"]:status="Wstrzymałem automatyczne szukanie numeru. Możesz sprawdzić ręcznie."
                return {"history":self.history(),"poll_status":status,"recovery":{"candidates":match["candidates"],"paused":paused}}
            with self.db:
                self.db.execute("INSERT INTO chat_runs(repo,run_id) VALUES(?,?)",(repo,rid))
                self.db.execute("DELETE FROM github_dispatch_pending WHERE repo=?",(repo,))
            saved=(rid,);recovered=True
        if not saved:
            if explicit:return self.result("Nie ma bieżącego zadania do sprawdzenia. Ukończone wyniki pozostają w rozmowie.")
            return {"history":self.history()}
        run_id=saved[0]
        if not re.fullmatch(r"[1-9][0-9]{0,20}",str(run_id)):raise ValueError("Nieprawidłowy zapisany numer wykonania.")
        try:r=self.s.repo.run_status(run_id)
        except Exception:return {"history":self.history(),"run_id":run_id,"poll_status":"Nie odczytano stanu GitHuba. Zachowuję zadanie i spróbuję ponownie."}
        if r.get("status")!="completed":return {"history":self.history(),"run_id":run_id,"poll_status":"GitHub nadal pracuje.","recovery_done":recovered}
        if r.get("conclusion")!="success":return self._finished(run_id,"Zadanie nie zakończyło się sukcesem. Sprawdź log wykonania.","failed")
        try:artifact=self.s.repo.artifacts(run_id)
        except Exception:return self._retry_result(run_id,explicit)
        kind="fallback" if artifact.get("snapshot_limited") else classify_artifact(artifact.get("artifacts"))
        if kind=="retry":return self._retry_result(run_id,explicit,artifact)
        if kind=="fallback":return self._finished(run_id,"Generator zakończył pracę. Podgląd nie jest dostępny lub przekracza limit; pliki wynikowe są w GitHubie.","preview_unavailable",artifact)
        try:
            png,archive=self.s.repo._preview_snapshot067(run_id,artifact,kind)
        except (ValueError,zipfile.BadZipFile,KeyError):return self._finished(run_id,"Generator zakończył pracę, ale nie można zweryfikować archiwum. Sprawdź pliki wynikowe w GitHubie.","invalid_archive",artifact)
        except Exception:return self._retry_result(run_id,explicit,artifact)
        text="Zadanie zakończone pomyślnie. Zweryfikowałem obraz; jest dostępny do pobrania." if kind=="photo" else "Gotowe. Oto podgląd i plik modelu 3D."
        result=self._finished(run_id,text,"verified",artifact,png,archive)
        if kind=="photo":
            try:self.s.m.add_verified("Generowanie obrazu GitHub","Potwierdzony obraz i zgodna suma SHA-256 po wykonaniu workflow.",{"result":"success","source":"GitHub Actions image report","repo":repo,"run_id":run_id,"sha256":hashlib.sha256(png).hexdigest()})
            except Exception:pass # verified result is already durably stored; do not retry the download
        return result
