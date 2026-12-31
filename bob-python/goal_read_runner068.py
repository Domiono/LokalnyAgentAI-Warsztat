"""Adapter of the existing local read plan; use from goal planner after authorization."""
import hashlib,re
import goal_contract068 as contract
import goal_runner068 as lifecycle
import natural_read_plan066 as legacy
from personal_memory import sensitive
from project_read import scrub
from natural_chat import fold
class ChatStore:
    def __init__(self,chat):self.db=chat.db
    def load(self):
        x=self.db.execute('SELECT value FROM chat_options WHERE name=?',(lifecycle.KEY,)).fetchone();return None if x is None else x[0]
    def save(self,raw):
        with self.db:self.db.execute('INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)',(lifecycle.KEY,raw))
    def clear(self):
        with self.db:self.db.execute('DELETE FROM chat_options WHERE name=?',(lifecycle.KEY,))
def goal_sha(text):return hashlib.sha256(text.encode()).hexdigest()
def descriptors(steps):
    return [{'id':f's{i}','tool':'local_preflighted_read','args':{'operations':[[k,list(args)] for k,args in ops],'answer_sha':None if answer is None else contract.digest(answer)},'effect':'local_read'} for i,(_,ops,answer) in enumerate(steps,1)]
def plan_for(chat,text,steps):
    if not legacy.safe(chat,steps):raise ValueError('unsafe scope')
    return contract.build(goal_sha(text),chat.project_key(),descriptors(steps))
def run(chat,text,steps,*,resume=False,cancelled=lambda:False,progress=lambda i,n:None,seconds=lifecycle.MAX_SECONDS,clock=__import__('time').monotonic):
    """Use actual existing bounded tools, not a second set of implementations."""
    plan=plan_for(chat,text,steps);expected={x['id']:(x,s) for x,s in zip(plan['steps'],steps)};observed={}
    def adapter(step):
        spec,s=expected[step['id']]
        if spec!=step or chat.project_key()!=plan['project'] or not legacy.safe(chat,[s]):raise ValueError('changed scope')
        report=legacy.step_report(chat,s)
        # Do not persist a purported result containing sensitive text or a
        # handler's explicit failure/unconfirmed output. No automatic repair.
        if not isinstance(report,str) or not report or len(report)>1000 or sensitive(report) or scrub(report)!=report or legacy.old.FAIL in report or re.search(r'wynik[^.\n]{0,80}niepotwierdzon|wynik czesciowy|niepotwierdzone wymiary',fold(report),re.I):
            return contract.step_result(step,'inconclusive',{},'Odczyt nie został w pełni potwierdzony.')
        result=contract.step_result(step,'verified',{'report_sha':contract.digest(report),'step_sha':contract.digest(spec)},report)
        observed[step['id']]=result
        return result
    def verify_saved(step,result):return chat.project_key()==plan['project'] and result['evidence']=={'report_sha':contract.digest(result['message']),'step_sha':contract.digest(step)} and not sensitive(result['message']) and scrub(result['message'])==result['message']
    def verify(step,result):return observed.get(step['id'])==result and verify_saved(step,result)
    return lifecycle.run(plan,ChatStore(chat),adapter,verify,validate_plan=contract.valid_plan,validate_result=contract.valid_result,verify_saved=verify_saved,resume=resume,cancelled=cancelled,progress=progress,seconds=seconds,clock=clock)
def recover(chat):
    """Reconstruct only from already-authorized recent exact user input."""
    row=lifecycle.load(ChatStore(chat))
    if row is None or row['project']!=chat.project_key():return None
    for role,content,reset in chat.db.execute('SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 40'):
        if reset:break
        if role=='user' and goal_sha(content)==row['goal_sha']:
            steps,error=legacy.prepare(legacy.request(content))
            if not error and plan_for(chat,content,steps)['plan_sha']==row['plan_sha']:return content,steps
    return None

def render(row):
    out=['Wyniki kolejnych lokalnych odczytów:']
    for i,r in enumerate(row['reports'],1):out.append(f"{i}. {r['result']['message']}")
    n=len(row['ids']);done=row['next']
    if row['phase']=='done':out.append('Każdy krok ma osobny wynik. Nie uruchamiałem kodu ani sieci i nie zmieniałem plików.')
    else:
        reason={'budget':'Limit czasu tego etapu','cancelled':'Przerwano na Twoje polecenie','unverified':'Następny wynik nie został potwierdzony','attempt_limit':'Osiągnięto limit prób'}.get(row['reason'],'Sesja została przerwana')
        out.append(f'{reason}. Zapisano {done} z {n} potwierdzonych wyników. Poprzednie wyniki dotyczą czasu odczytu. Nie uruchomiłem kolejnych kroków automatycznie.')
        if row['reason']!='attempt_limit':out.append('Możesz wznowić ten sam plan. Wcześniejsze potwierdzone kroki nie zostaną powtórzone.')
    return '\n'.join(out)
