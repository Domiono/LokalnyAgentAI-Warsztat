"""Public synthetic QA inputs only. No user file, no dynamic code."""
import csv,io
TITLE='Raport testowy';ASK='Polacz dwie tabele testowe';LEFT='Karty';RIGHT='Przeglady'
GOAL={'platform':'android','network':'none','title':TITLE,'nodes':[{'id':'f1','op':'file','format':'csv','label':LEFT,'separator':'comma'},{'id':'f2','op':'file','format':'csv','label':RIGHT,'separator':'comma'},{'id':'r1','op':'merge_equal','left':'f1','right':'f2','left_key':'Kod','right_key':'Ref','left_columns':['Nazwa'],'right_columns':['Kwota']}],'outputs':[{'ref':'r1','label':'Raport','export':'csv'}]}
SAMPLE_A='Kod,Nazwa\n007,Jeden\n7,Dwa'
SAMPLE_B='Ref,Kwota\n7,5\n007,9'
SAMPLE_PREVIEW='Kod | Nazwa | Kwota\n007 | Jeden | 9\n7 | Dwa | 5\n'
def records(rows):return ('\n'.join(','.join(r) for r in rows)+'\n').encode()
FILES={
 'merge078-left.csv':records([['Kod','Nazwa'],['007','Żuraw'],[' 007 ','Łąka'],['7','Świt']]),
 'merge078-right.csv':records([['Ref','Kwota'],['7','11'],['007','123'],[' 007 ','55']]),
 'merge078-blank-left.csv':records([['Kod','Nazwa'],['\u00a0','Żuraw']]),
 'merge078-blank-right.csv':records([['Ref','Kwota'],['\u00a0','123']])
}
EXPECTED_ROWS=[['Kod','Nazwa','Kwota'],['007','Żuraw','123'],[' 007 ','Łąka','55'],['7','Świt','11']]
buf=io.StringIO(newline='');csv.writer(buf,quoting=csv.QUOTE_ALL,lineterminator='\r\n').writerows(EXPECTED_ROWS);EXPECTED_CSV=buf.getvalue().encode()
PREVIEW=''.join(' | '.join(r)+'\n' for r in EXPECTED_ROWS)
SOURCE_NAME='Bob-Polaczenie-CSV-source.zip';EXPORT_NAME='Bob-wynik.csv'
