import unittest
from dataclasses import replace
from privacy_admission import *

class Admission(unittest.TestCase):
    def setUp(self):
        self.key=b"review-only synthetic test key!!"*2
        self.now=1000
        self.a=PrivacyAdmission(1,"fixture-room","peer","track",1,MODEL,PURPOSE,
                                "verified-consent-fixture","verified-entitlement-fixture","nonce",990,1100)
        self.claimed=set()
        self.revoked=False
    def issue(self,a=None,consent=True,free=True):
        return issue_review_receipt(a or self.a,separate_key=self.key,now=self.now,
                     verified_consent=lambda _:consent,verified_free_entitlement=lambda _:free)
    def verifier(self,gen=1):
        def claim(a):
            if a.nonce in self.claimed:return False
            self.claimed.add(a.nonce);return True
        return Verifier(separate_key=self.key,expected_room_generation=gen,
                        now=lambda:self.now,claim_nonce=claim,is_revoked=lambda _:self.revoked)
    def check(self,v,token,**extras):
        req=dict(room="fixture-room",participant_sid="peer",track_sid="track",model=MODEL)
        req.update(extras)
        return v.verify(token,**req)
    def test_requires_both_independent_checks(self):
        for c,f in ((False,True),(True,False),(None,True),(True,1)):
            with self.assertRaises(ValueError):self.issue(consent=c,free=f)
    def test_exact_binding_wrong_model_sid_track_or_generation(self):
        token=self.issue()
        for v,kw in [(self.verifier(2),{}),(self.verifier(),{"model":"other"}),
                    (self.verifier(),{"participant_sid":"replacement"}),
                    (self.verifier(),{"track_sid":"replacement"}),
                    (self.verifier(),{"room":"different"})]:
            self.assertFalse(self.check(v,token,**kw))
        self.assertTrue(self.check(self.verifier(),token))
    def test_replay_across_verifier_and_revocation(self):
        token=self.issue();v=self.verifier()
        self.assertTrue(self.check(v,token));self.assertTrue(self.check(v,token))
        self.assertFalse(self.check(self.verifier(),token))
        self.revoked=True;self.assertFalse(self.check(v,token))
    def test_tamper_expiry_and_wrong_token(self):
        token=self.issue();v=self.verifier()
        self.assertFalse(self.check(v,token[:-2]+"AA"))
        self.assertTrue(self.check(v,token))
        self.now=1100;self.assertFalse(self.check(v,token))
        with self.assertRaises(ValueError):self.issue(replace(self.a,expires_at=2000))
    def test_new_receipt_not_swapped_after_claim(self):
        v=self.verifier();token=self.issue()
        self.assertTrue(self.check(v,token))
        new=self.issue(replace(self.a,nonce="new"))
        self.assertFalse(self.check(v,new))
if __name__=="__main__":unittest.main()
