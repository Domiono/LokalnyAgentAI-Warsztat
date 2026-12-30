from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace, LocalModel
from gui import State
from context_window059 import fit,tokens,LIMIT_MESSAGE,COUNT_MESSAGE


def row(role,value):
    return {"role":role,"content":value}


class ContextCases(unittest.TestCase):
    def setUp(self):
        self.rows=[row("system","Odpowiadaj po polsku."),row("user","A"*1600),row("assistant","B"*1100),
                   row("user","C"*1200),row("assistant","D"*500),row("user","E"*2100+" 🐟 KONIEC")]
        self.body={"messages":self.rows,"max_tokens":900,"temperature":.65}

    def test_keep_latest(self):
        def count(body):
            self.assertEqual(body["messages"][-1],self.rows[-1])
            return {6:3999,4:2930,2:1700}[len(body["messages"])]
        adjusted=fit(self.body,3072,count)
        self.assertEqual(adjusted["messages"],[self.rows[0],self.rows[-1]])
        self.assertEqual(adjusted["max_tokens"],900)
        self.assertEqual(self.body["messages"],self.rows)
        self.assertEqual(len(self.rows),6)
        self.assertEqual(adjusted["temperature"],.65)

    def test_control_reserve(self):
        result=fit(self.body,2048,lambda body:1600)
        self.assertEqual(result["max_tokens"],400)
        self.assertEqual(len(result["messages"]),6)
        with self.assertRaisesRegex(ValueError,LIMIT_MESSAGE[:18]):
            fit(self.body,2048,lambda body:2500)
        result=fit(self.body,2048,lambda body:1900)
        self.assertEqual(result["max_tokens"],100)
        self.assertEqual(len(result["messages"]),2)

    def test_no_tokenizer_when_short(self):
        short={"messages":[row("user","Krótka prośba.")],"max_tokens":320}
        self.assertEqual(fit(short,2048,lambda body:self.fail("unnecessary counter")),short)

    def test_failed_tokenizer(self):
        calls=[]
        def missing(body):
            calls.append(1)
            raise TimeoutError
        with self.assertRaisesRegex(ValueError,COUNT_MESSAGE[:22]):
            fit(self.body,2048,missing)
        self.assertEqual(calls,[1])
        self.rows[-1]=row("user","Krótko.")
        result=fit(self.body,2048,missing)
        self.assertEqual(result["messages"],[self.rows[0],self.rows[-1]])
        self.assertEqual(calls,[1,1])

    def test_scoped_templates(self):
        with patch("context_window059.send_aux",side_effect=[{"prompt":"ABC"},{"tokens":[1,2,3]}]) as post:
            self.assertEqual(tokens(4000,"test",self.body),3)
            self.assertEqual([call.args[2] for call in post.call_args_list],["/apply-template","/tokenize"])
            self.assertEqual(post.call_args.args[3],{"content":"ABC","parse_special":True,"add_special":True})
        for item in ([],[True],[None],["1"],"a"):
            with patch("context_window059.send_aux",side_effect=[{"prompt":"abc"},{"tokens":item}]):
                with self.assertRaises(ValueError):
                    tokens(4000,"test",self.body)

    def test_final_text_unchanged(self):
        class Text:
            def write_text(self,messages):
                self.rows=messages
                return "OK"
        with tempfile.TemporaryDirectory() as td:
            model=Text()
            state=State(Workspace(td),Memory(":memory:"),model)
            question="Napisz opis "+("dolina i góry, "*430)+"ZAKOŃCZ SŁOWEM RZEKA 🐟"
            result=state.chat.send(question)
            self.assertEqual(result["answer"],"OK")
            self.assertEqual(model.rows[-1],row("user",question))
            state.m.db.close()

    def test_truncated_reply_not_accepted(self):
        partial={"choices":[{"finish_reason":"length","message":{"content":"Tekst urwany w"}}]}
        with patch("agent.request_json",return_value=partial):
            with self.assertRaisesRegex(ValueError,"osiągnął limit"):
                LocalModel(3007).write_text(self.rows)

    def test_grammar_only_for_managed_writer(self):
        model=LocalModel(3007)
        request=[row("user","Napisz zdanie.")]
        grammar='root ::= "Próba."'
        with patch("agent.request_json",return_value={"choices":[{"message":{"content":"Próba."}}]}) as complete:
            with self.assertRaises(ValueError):
                model.write_text(request,grammar=grammar)
            model.managed_context=4096
            with self.assertRaises(ValueError):
                model.write_text(request,grammar=grammar)
            model.managed_writer_grammar=True
            for invalid in ("",42,"root"+"a"*8192,"root\x00"):
                with self.assertRaises(ValueError):
                    model.write_text(request,grammar=invalid)
            complete.assert_not_called()
            self.assertEqual(model.write_text(request,grammar=grammar),"Próba.")
            self.assertEqual(complete.call_args.args[1]["grammar"],grammar)
            self.assertEqual(complete.call_args.args[1]["max_tokens"],84)
            self.assertEqual(complete.call_args.args[1]["temperature"],0.0)
            self.assertEqual(model.write_text(request),"Próba.")
            self.assertNotIn("grammar",complete.call_args.args[1])

    def test_integration_only_for_managed_model(self):
        model=LocalModel(3007)
        with patch("context_window059.tokens",return_value=4000) as count, \
                patch("agent.request_json",return_value={"choices":[{"message":{"content":"OK"}}]}) as complete:
            self.assertEqual(model.write_text(self.rows),"OK")
            count.assert_not_called()
            model.managed_context=3072
            with self.assertRaisesRegex(ValueError,LIMIT_MESSAGE[:18]):
                model.write_text(self.rows)
            self.assertEqual(count.call_count,3)
            self.assertEqual(complete.call_count,1)
