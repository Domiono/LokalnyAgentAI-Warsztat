"""Actual JVM reader on additional unfamiliar synthetic paragraphs and CSV quoting."""
import json,tempfile
from pathlib import Path
from proof import execute,docx,exported,graph,f,n,out
ROOT=Path(__file__).resolve().parents[1]
def main():
 with tempfile.TemporaryDirectory() as td:
  t=Path(td)
  direct=json.loads((ROOT/'artifacts/app5-goal.json').read_bytes())
  doc=docx(['Protokół: Łódź – 21°C','Nowy akapit & kontrola <ok>','Dwa śruby; gotowe.'])
  expected='Protokół: Łódź – 21°C\nNowy akapit & kontrola <ok>\nDwa śruby; gotowe.\n'
  result=execute(t,direct,{'document':doc})[0]
  assert result['preview']==expected and exported(result)==expected.encode('utf-8')
  print('PASS direct standalone DOCX reader graph preserves actual Unicode/text/paragraph breaks and exact TXT bytes; no fixed task aliases')
  q=graph('Kontrola treści tabeli',[f('rows','csv','Tabela','semicolon'),n('odd','where','rows',column='Stan',literal='OK',match='equals',case_sensitive=True),n('pick','columns','odd',columns=['Notatka','Stan']),n('num','count','odd')],[out('pick','Tabela po filtrze','csv'),out('num','Liczba')])
  raw='Notatka;Stan;Liczba\r\n"tekst; cytat ""A""";OK;2\r\n"wiersz\ndrugi";OK;3\r\n"inne";NIE;1\r\n'.encode()
  result=execute(t,q,{'rows':raw})
  assert result[1]['preview']=='2' and exported(result[0])=='"Notatka","Stan"\r\n"tekst; cytat ""A""","OK"\r\n"wiersz\ndrugi","OK"\r\n'.encode()
  print('PASS unfamiliar CSV quoted separators, escaped quotes, multiline cell and exact projected CSV output')
if __name__=='__main__':main()
