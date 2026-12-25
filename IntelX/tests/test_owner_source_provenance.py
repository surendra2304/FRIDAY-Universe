"""Synthetic owner-report provenance regressions. No providers or source fetches."""
import unittest
from types import SimpleNamespace as NS

from intelx.core.citation_integrity import check_claim
from intelx.core.report import filter_and_ground_findings
from intelx.api.canonical_projection import _chunk_for_span
from intelx.api.latest_research import _public_reference


def fixture(quote="Revenue changed -5 percent.", text=None):
    claim={"id":"c","source_id":"s","document_id":"d","chunk_id":"ch",
           "text":text or quote,"quote":quote,"span_start":0,"span_end":len(quote),
           "origin":"EXTRACTED","status":"ACTIVE"}
    return (claim, {"id":"s","retrieved_at":"2020-01-01T00:00:00Z"}, {"id":"d","source_id":"s","text":quote+" tail"},
            {"id":"ch","document_id":"d","start_char":0,"end_char":len(quote),"text":quote})


class TestStrictSourceEvidence(unittest.TestCase):
    def test_signed_percentage_and_magnitude_consistency(self):
        cases=[
            ("Revenue changed -5 percent.","Revenue changed +5 percent.",False),
            ("Revenue changed −5 percent.","Revenue changed -5%.",True),
            ("Revenue reached 250 million.","Revenue reached 250 billion.",False),
            ("Revenue reached 250 million.","Revenue reached 250.00 million.",True),
            ("Revenue changed -5 percent.","Revenue changed -5.",False),
            ("Revenue reached 1,000 points.","Revenue reached 1000 points.",True),
        ]
        for quote,text,wanted in cases:
            with self.subTest(text=text):
                self.assertEqual(check_claim(*fixture(quote,text)).grounding_ok,wanted)

    def test_exact_resolved_rows_required(self):
        for index in (1,2,3):
            with self.subTest(index=index):
                rows=fixture();rows[index]["id"]="unrelated"
                self.assertFalse(check_claim(*rows).grounding_ok)

    def test_chunk_coordinates_contain_nonempty_quote(self):
        for updates in ({"start_char":-1},{"start_char":False},{"end_char":999},{"start_char":None},
                        {"end_char":0,"text":""},{"end_char":7,"text":"Revenue"},{"text":"wrong"}):
            with self.subTest(updates=updates):
                claim,source,document,chunk=fixture()
                chunk.update(updates)
                self.assertFalse(check_claim(claim,source,document,chunk).grounding_ok)

    def test_projection_never_borrows_partial_chunk(self):
        left,right,wide=NS(start_char=0,end_char=10),NS(start_char=10,end_char=20),NS(start_char=0,end_char=20)
        for chunks,start,end,wanted in [
            ([left,right],0,10,left),([left,right],10,20,right),([left,right],9,11,None),
            ([left,right],10,10,None),([left,right],21,22,None),([wide,left],1,5,left),
            ([left,right],-1,3,None),([left,right],False,3,None)
        ]:
            with self.subTest(start=start,end=end):
                self.assertIs(_chunk_for_span(chunks,start,end),wanted)

    def test_finding_numbers_and_citations_are_consistent(self):
        a={"id":"a","text":"Revenue was 250 million, growth −5 percent.",
           "quote":"Revenue was 250 million, growth −5 percent.","status":"ACTIVE"}
        b={"id":"b","text":"Users reached 1,000.","quote":"Users reached 1,000.","status":"ACTIVE"}
        c={"id":"c","text":"Growth was 5 percent.","quote":"Growth was -5 percent.","status":"ACTIVE"}
        good=NS(grounding_ok=True,is_inference=False,exists=True,span_verified=True,failures=[])
        bad=NS(grounding_ok=False,is_inference=False,exists=True,span_verified=False,failures=["bad"])
        cases=[
            ("Revenue was 250 million.",["a"],{"a":a},{"a":good},True,["a"]),
            ("Revenue was 250.00 million",["a"],{"a":a},{"a":good},True,["a"]),
            # Numeric equality alone cannot verify a changed predicate.
            ("Revenue reached 250.00 million",["a"],{"a":a},{"a":good},False,[]),
            ("Growth was -5%",["a"],{"a":a},{"a":good},True,["a"]),
            ("250 million and 250 million",["a"],{"a":a},{"a":good},True,["a"]),
            ("250 million; 1000 users",["a","b"],{"a":a,"b":b},{"a":good,"b":good},False,[]),
            ("1000 users",["a","b"],{"a":a,"b":b},{"a":good,"b":good},True,["b"]),
            ("Revenue was 251 million",["a"],{"a":a},{"a":good},False,[]),
            ("Revenue was 250 billion",["a"],{"a":a},{"a":good},False,[]),
            ("Growth was +5 percent.",["a"],{"a":a},{"a":good},False,[]),
            ("Growth was -5.",["a"],{"a":a},{"a":good},False,[]),
            ("Growth was 5 percent.",["c"],{"c":c},{"c":good},False,[]),
            ("Revenue was 250 million",["a","b","missing","a"],{"a":a,"b":b},{"a":good,"b":bad},True,["a"]),
            ("Revenue was 251 million",["a"],{"a":a},None,True,["a"]),
        ]
        for stmt,ids,claims,integrity,wanted,verified_ids in cases:
            with self.subTest(stmt=stmt,ids=ids):
                g,u=filter_and_ground_findings([{"statement":stmt,"claim_ids":ids,"claim_ids_json":ids}],claims,integrity)
                self.assertEqual(bool(g),wanted)
                if wanted:
                    self.assertEqual(g[0]["claim_ids"],verified_ids)
                    self.assertEqual(g[0]["claim_ids_json"],verified_ids)
                else:
                    self.assertTrue(u[0]["unverified_reason"])

    def test_private_and_ambiguous_urls_not_surfaced(self):
        for value in ("http://127.0.0.1/x","http://0x7f.0.0.1/x","http://127.1/x",
                      "http://224.0.0.1/x","https://foo.home.arpa/x","http://foo.internal/x",
                      "http://user@public.example.org/x","https://example.org:bogus/x",
                      "https://example.org/a?X-Amz-Signature=fixture",
                      "https://example.org/a\n","https://example.org\\path"):
            with self.subTest(value=value):
                self.assertFalse(_public_reference(value))
        self.assertTrue(_public_reference("https://example.org/report?a=1"))
