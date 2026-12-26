import unittest
from google.genai import types,_live_converters
from strict_transcript import StrictTurn,ProviderFinal,ExclusiveSpeechDispatch

def msg(**content):
    raw={"serverContent":content}
    return types.LiveServerMessage.model_validate(_live_converters._LiveServerMessage_from_mldev(raw))

class StrictTests(unittest.TestCase):
    def setUp(self):
        self.key=(1,5,7)
        self.gate=StrictTurn(room_generation=1,epoch=5,utterance=7)

    def test_interim_never_final(self):
        self.assertIsNone(self.gate.local_eos(self.key))
        for event in [msg(interimInputTranscription={"text":"Hello"}),msg(turnComplete=True),
                      msg(generationComplete=True),msg(modelTurn={"parts":[{"text":"Not ASR"}]})]:
            self.assertIsNone(self.gate.provider_message(self.key,event))

    def test_provider_final_after_eos_exact_once(self):
        self.gate.local_eos(self.key)
        event=msg(inputTranscription={"text":"హలో FRIDAY","languageCode":"te-IN"})
        self.assertEqual(self.gate.provider_message(self.key,event),ProviderFinal(*self.key,"హలో FRIDAY","te-IN"))
        self.assertIsNone(self.gate.provider_message(self.key,event))
        self.assertIsNone(self.gate.local_eos(self.key))

    def test_final_before_eos_unknown_language(self):
        event=msg(inputTranscription={"text":"Hello"})
        self.assertIsNone(self.gate.provider_message(self.key,event))
        self.assertIsNone(self.gate.provider_message(self.key,event))
        self.assertEqual(self.gate.local_eos(self.key),ProviderFinal(*self.key,"Hello",None))

    def test_conflicting_finals_fail_closed(self):
        self.gate.provider_message(self.key,msg(inputTranscription={"text":"Hello"}))
        self.gate.provider_message(self.key,msg(inputTranscription={"text":"second"}))
        self.assertIsNone(self.gate.local_eos(self.key))

    def test_explicit_unfinished_blank_and_wrong_epoch(self):
        self.gate.local_eos(self.key)
        for t in ({"text":"Hello","finished":False},{"text":"  "}):
            self.assertIsNone(self.gate.provider_message(self.key,msg(inputTranscription=t)))
        self.assertIsNone(self.gate.provider_message((1,4,7),msg(inputTranscription={"text":"stale"})))
        self.assertEqual(self.gate.provider_message(self.key,msg(inputTranscription={"text":"new","finished":True})).text,"new")

    def test_close_pending_no_replay(self):
        self.gate.provider_message(self.key,msg(inputTranscription={"text":"old"}))
        self.gate.close()
        self.assertIsNone(self.gate.local_eos(self.key))
        self.assertIsNone(self.gate.provider_message(self.key,msg(inputTranscription={"text":"late"})))

    def test_goaway_interrupt(self):
        for event in (types.LiveServerMessage.model_validate({"go_away":{}}),msg(interrupted=True)):
            g=StrictTurn(room_generation=1,epoch=5,utterance=7)
            g.provider_message(self.key,event)
            self.assertIsNone(g.local_eos(self.key))
            self.assertIsNone(g.provider_message(self.key,msg(inputTranscription={"text":"late"})))

    def test_exclusive_dispatch(self):
        for enabled,source,wrong in ((True,"dedicated","realtime"),(False,"realtime","dedicated")):
            d=ExclusiveSpeechDispatch(dedicated_enabled=enabled,room_generation=1)
            key=d.begin(epoch=5,utterance=7)
            f=ProviderFinal(*key,"Hello",None)
            self.assertFalse(d.accept(source=wrong,final=f))
            self.assertTrue(d.accept(source=source,final=f))
            self.assertFalse(d.accept(source=source,final=f))
            with self.assertRaises(ValueError): d.begin(epoch=5,utterance=8)
            new=d.begin(epoch=6,utterance=8)
            self.assertFalse(d.accept(source=source,final=f))
            self.assertTrue(d.accept(source=source,final=ProviderFinal(*new,"Hello",None)))
            d.close()
            self.assertFalse(d.accept(source=source,final=ProviderFinal(*new,"late",None)))
if __name__=="__main__":unittest.main()
