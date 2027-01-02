"""Source-only reviewed archive provider. No compiler, install or tool dispatch."""
import io,stat,zipfile,zlib
import document_merge078 as graph
KIND="document_merge078"
STEM="Bob-Document-Merge"
def source_goal(raw):
    try:
        # Exact new format uses only the seven pinned source members. Catch
        # malformed/encrypted data before any extraction or runtime.
        if type(raw)is not bytes or not 22<=len(raw)<=65536:return None
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            infos=z.infolist()
            if len(infos)!=7 or len({i.filename for i in infos})!=7 or any(
                i.is_dir() or stat.S_ISLNK(i.external_attr>>16) or i.flag_bits&1 or
                i.compress_type not in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED) or
                not 0<=i.file_size<=30000 for i in infos):return None
        return graph.source_goal(raw)
    except (ValueError,TypeError,KeyError,OSError,RuntimeError,zipfile.BadZipFile,zlib.error,UnicodeError,RecursionError):return None
def source_archive(goal):
    raw=graph.source_archive(goal)
    if source_goal(raw)!=goal:raise ValueError("Niepotwierdzone źródło połączenia.")
    return raw
def toolchain_status():return False
def build_archive(raw):raise ValueError("Niezweryfikowana kompilacja tego profilu.")
