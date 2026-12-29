"""Time of successful capture from this device clock, not a freshness guarantee."""
import time,datetime
def now_ms():return time.time_ns()//1_000_000
def label(source):
    stamp=source.get("read_at_epoch_ms") if isinstance(source,dict) else None
    if type(stamp) is not int or not 0<stamp<4102444800000:return "Czas odczytu nie został zapisany."
    try:text=datetime.datetime.fromtimestamp(stamp/1000,datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    except (ValueError,OverflowError,OSError):return "Czas odczytu nie został zapisany."
    return "Odczyt zapisany: "+text+" (zegar urządzenia)."
