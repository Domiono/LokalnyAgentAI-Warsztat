"""Prioritize trustworthy-format declarations, never infer event freshness."""
import datetime
import source_dates065
def rank(row,today=None):
 if today is None:today=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
 dates=row.get("source_dates065")
 if not isinstance(dates,dict):return ""
 def valid(k):
  item=dates.get(k)
  if item is None:return None
  if not isinstance(item,dict) or item.get("invalid") is not False:return ""
  days=item.get("days")
  if not isinstance(days,list) or len(days)!=1:return ""
  value=days[0]
  return value if source_dates065.day(value)==value and value<=today else ""
 p,u=valid("published"),valid("updated")
 if p=="" or u=="" or p and u and u<p:return ""
 return u or p or ""
