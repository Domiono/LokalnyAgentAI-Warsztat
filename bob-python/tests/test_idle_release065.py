import tempfile,unittest
from engine_lazy_fixture065 import Fixture
from idle_release065 import IdleRelease,IdleHTTPServer

class TestIdleRelease(unittest.TestCase):
    def test_idle_offline_commands_do_not_keep_real_process_resident(self):
        with tempfile.TemporaryDirectory() as td,Fixture(td) as f:
            time=[0]
            idle=IdleRelease(clock=lambda:time[0],idle_seconds=180)
            self.assertFalse(idle.after_request_or_tick(f.manager))
            time[0]=170
            self.assertFalse(idle.after_request_or_tick(f.manager))
            # Complete a genuine conversation at timestamp 170; reset deadline.
            self.assertEqual(f.state.chat.send("Cześć co słychać?")["answer"],"QA odpowiedź rozmowy.")
            self.assertFalse(idle.after_request_or_tick(f.manager))
            time[0]=349
            self.assertIn("200 bar = 20 MPa",f.state.chat.send("Przelicz 200 bar na MPa")["answer"])
            self.assertFalse(idle.after_request_or_tick(f.manager))
            self.assertEqual(len(f.launches),1)
            time[0]=350
            self.assertTrue(idle.after_request_or_tick(f.manager))
            self.assertIsNotNone(f.launches[0][1].poll())
            self.assertFalse(f.manager.is_ready())
            self.assertIn("200 bar = 20 MPa",f.state.chat.send("Przelicz 200 bar na MPa")["answer"])
            self.assertEqual(len(f.launches),1)
            self.assertEqual(f.state.chat.send("Cześć co słychać?")["answer"],"QA odpowiedź rozmowy.")
            self.assertTrue(f.manager.is_ready());self.assertEqual(len(f.launches),2)
    def test_non_owned_or_coder_process_never_released(self):
        with tempfile.TemporaryDirectory() as td,Fixture(td) as f:
            now=[0];idle=IdleRelease(clock=lambda:now[0],idle_seconds=1)
            self.assertFalse(idle.after_request_or_tick(object()))
            with f.manager.coding():
                self.assertFalse(idle.after_request_or_tick(f.manager))
                now[0]=10
                self.assertFalse(idle.after_request_or_tick(f.manager))
                self.assertTrue(f.manager.is_ready())

if __name__=="__main__":unittest.main()
