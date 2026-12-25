"""Acceptance metadata never exposes raw utterances, IDs, or amounts."""
import pytest
from friday.voice.acceptance_metadata import transcript_script, signed_read_receipt_kind


@pytest.mark.parametrize("raw,expected",[
 ("నమస్కారం", "telugu_script"), ("FRIDAY Python API", "latin_script"),
 ("FRIDAY, తెలుగు", "telugu_and_latin"), ("これはテスト", "other_or_mixed"),
 ("123?!", "no_letters"), ("", "unknown"), (None, "unknown"),
 ("A"*6001, "unknown"), ("Nenu telugu matladutunnanu", "latin_script"),
])
def test_script_category_only(raw,expected):
    assert transcript_script(raw)==expected


def aggregate_meta():
    return {"semantic_disposition":"read","read_only":True,"action_authorized":False,
        "plan_validated":True,"success":True,"confirmed_read_count":1,
        "agent_results":{"stratex.stored_aggregate":{
          "confirmed":True,"partial_evidence":False,"method":"LOCAL_READ",
          "source_receipt_verified":True,"request_attempted":False,"http_receipts":[],
          "read_endpoints":["stratex.sealed_receipt_slot"],"automatic_retry":False,
        }}}


def test_exact_aggregate_provenance_marker():
    m=aggregate_meta()
    m["reply"]="fixture PRIVATE 12345678"
    assert signed_read_receipt_kind(m)=="stratex_stored_aggregate_confirmed"


@pytest.mark.parametrize("field,value",[("success",False),("read_only",1),("action_authorized",True),
    ("plan_validated",False),("confirmed_read_count",True),("confirmed_read_count",2),
    ("semantic_disposition","unavailable")])
def test_invalid_top_level_never_positive(field,value):
    m=aggregate_meta();m[field]=value
    assert signed_read_receipt_kind(m)=="read_not_confirmed"


@pytest.mark.parametrize("field,value",[("confirmed",False),("source_receipt_verified",False),
    ("partial_evidence",True),("request_attempted",True),("http_receipts",[{"status":200}]),
    ("method","GET"),("read_endpoints",["untrusted"]),("automatic_retry",True)])
def test_invalid_aggregate_evidence_never_positive(field,value):
    m=aggregate_meta();m["agent_results"]["stratex.stored_aggregate"][field]=value
    assert signed_read_receipt_kind(m)=="read_not_confirmed"


def test_exact_configured_inference_only():
    m=aggregate_meta()
    m["agent_results"]={"inference.catalogue":{"confirmed":True,"partial_evidence":False,
       "request_attempted":True,"read_endpoints":["/v1/models"],"automatic_retry":False,
       "http_receipts":[{"method":"GET","endpoint":"/v1/models","http_status":200}]}}
    assert signed_read_receipt_kind(m)=="inference_catalogue_confirmed"
    m["agent_results"]["inference.catalogue"]["http_receipts"][0]["http_status"]=404
    assert signed_read_receipt_kind(m)=="read_not_confirmed"
