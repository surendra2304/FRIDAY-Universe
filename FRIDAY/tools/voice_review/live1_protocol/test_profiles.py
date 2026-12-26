import unittest
from google import genai
from google.genai import types, _common, _live_converters
from profiles import *

def wire(model, config):
    # Installed pinned SDK's actual Bidi serialization; dummy key never used.
    c=genai.Client(api_key="offline-dummy")
    request=_common.convert_to_dict(_live_converters._LiveConnectParameters_to_mldev(
        c._api_client, types.LiveConnectParameters(model=model,config=config).model_dump(exclude_none=True)))
    del request["config"]
    return _common.encode_unserializable_types(request)["setup"]

class Contract(unittest.TestCase):
    def test_live_setup(self):
        s=wire(LIVE_MODEL, live_config(system_instruction="Synthetic fixture", voice="Puck"))
        self.assertEqual(s["model"],"models/gemini-live-1")
        self.assertEqual(s["generationConfig"]["responseModalities"],["AUDIO"])
        self.assertEqual(s["inputAudioTranscription"],{})
        self.assertEqual(s["outputAudioTranscription"],{})
        self.assertNotIn("historyConfig",s)
        self.assertIn("systemInstruction",s)

    def test_transcribe_setup(self):
        s=wire(TRANSCRIBE_MODEL,transcript_config())
        self.assertEqual(s["generationConfig"]["responseModalities"],["TEXT"])
        self.assertEqual(s["inputAudioTranscription"],{"language_codes":[]})
        self.assertNotIn("tools",s)
        self.assertNotIn("systemInstruction",s)
        self.assertNotIn("outputAudioTranscription",s)
        self.assertNotIn("historyConfig",s)

    def test_authority(self):
        self.assertEqual(typed_user_turn("Hello")[0].role,"user")
        for role in ("model","system","developer",None):
            with self.assertRaises(ValueError):
                validate_live_turns([types.Content(role=role,parts=[types.Part(text="old")])])

    def test_final_separation(self):
        m=types.LiveServerMessage(server_content=types.LiveServerContent(
            interim_input_transcription=types.Transcription(text="Hello"),
            input_transcription=types.Transcription(text="హలో")))
        self.assertEqual(read_transcription(m),("Hello","హలో"))
        m.server_content.input_transcription=None
        self.assertEqual(read_transcription(m),("Hello",None))
        m.server_content.model_turn=types.Content(parts=[types.Part(text="not ASR")])
        self.assertEqual(read_transcription(m),("Hello",None))
        m.server_content.turn_complete=True
        self.assertEqual(read_transcription(m),("Hello",None))
        self.assertEqual(read_transcription(types.LiveServerMessage()),(None,None))

    def test_pcm(self):
        self.assertEqual(pcm_chunk(bytes(3200)).mime_type,"audio/pcm;rate=16000")
        for n in (0,3199,3201,1600,6400):
            with self.assertRaises(ValueError): pcm_chunk(bytes(n))

if __name__ == "__main__": unittest.main()
