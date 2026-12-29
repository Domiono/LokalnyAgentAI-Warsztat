"""Private, bounded receipt history; does not execute, restore or expose source."""
import datetime,re
from followup import folded
MAX_ROWS=30

def requested(text):
    t=folded(text).rstrip(" .!?")
    return bool(re.fullmatch(r"(?:prosze )?(?:pokaz|wyswietl|podaj) (?:mi )?(?:historie zmian|historie poprawek|historie zmian projektu|ostatnie zapisane zmiany)",t))

class EditHistory:
    def __init__(self,db):
        self.db=db
        with db:db.execute("CREATE TABLE IF NOT EXISTS edit_history051(id INTEGER PRIMARY KEY,project TEXT,path TEXT,operation TEXT,created TEXT)")
    def record(self,project,path,operation):
        if operation not in ("save","undo") or not path or len(path)>512 or "\n" in path or "\r" in path:raise ValueError("Nieprawidłowe potwierdzenie.")
        now=datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")
        with self.db:
            self.db.execute("INSERT INTO edit_history051(project,path,operation,created) VALUES(?,?,?,?)",(project,path,operation,now))
            self.db.execute("DELETE FROM edit_history051 WHERE id NOT IN (SELECT id FROM edit_history051 ORDER BY id DESC LIMIT ?)",(MAX_ROWS,))
    def summary(self,project):
        rows=self.db.execute("SELECT path,operation,created FROM edit_history051 WHERE project=? ORDER BY id DESC LIMIT 10",(project,)).fetchall()
        if not rows:return "Nie ma zapisanej historii potwierdzonych pojedynczych zmian w tym projekcie. Historia zaczyna się od tej wersji Boba."
        lines=["Ostatnie potwierdzone pojedyncze zmiany w projekcie:"]
        for path,operation,created in rows:
            lines.append(f"• {created} — {'cofnięto' if operation=='undo' else 'zapisano'}: {path}")
        lines.append("To potwierdzenia zapisu z czasu wykonania, nie aktualny stan plików. Nie uruchamiałem projektu.")
        return "\n".join(lines)
