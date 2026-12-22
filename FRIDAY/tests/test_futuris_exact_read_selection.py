"""Actual owner HTTP dispatch for explicit Futuris selection and evidence integrity."""
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
from fastapi.testclient import TestClient

from friday.agent import specialist_result_reads as reads
from friday.api import server

RESOLVED = "Read-only. Show Futuris latest resolved forecast and its recorded outcome. Do not create a forecast."
PRODUCED = "Tell me Futuris latest completed forecast and resolution. Do not create a forecast."
OWNER = "synthetic-forecast-owner-key"


def forecast(selection="latest_resolved_by_as_of", state="resolved", resolution="recorded", evaluation="recorded"):
    return {"status":"found", "selection":selection, "prediction_is_not_authorization":True,
            "executable_commands":[],
            "forecast":{"forecast_id":"fixture-f1", "target":"fixture",
                        "as_of":datetime.now(timezone.utc).isoformat(),
                        "status":state, "data_status":"recorded",
                        "evidence_class":"synthetic", "evidence_class_recorded":True,
                        "prediction":3},
            "resolution":{"status":resolution, **({"forecast_id":"fixture-f1","observed_value":4} if resolution=="recorded" else {})},
            "evaluation":{"status":evaluation, **({"forecast_id":"fixture-f1","abs_error":1} if evaluation=="recorded" else {})}}


def invoke(prompt, payload, status=200):
    calls=[]
    real=httpx.AsyncClient
    def handler(request):
        calls.append((request.method,request.url.host,request.url.path,dict(request.url.params)))
        return httpx.Response(status,json=payload)
    fleet=SimpleNamespace(futuris_url="https://futuris.invalid",futuris_key="synthetic-forecast-peer-key")
    with patch.object(reads.httpx,"AsyncClient",side_effect=lambda **kw:real(transport=httpx.MockTransport(handler),**kw)), \
         patch.object(server,"fleet_client",fleet), \
         patch.object(server,"_control_secret",return_value=OWNER), \
         patch.object(server.agent,"process_message",side_effect=AssertionError("No brain dispatch")), \
         patch.object(server,"_begin_conversation_entry",AsyncMock(return_value=SimpleNamespace(id="synthetic"))), \
         patch.object(server,"_finalize_conversation_entry",AsyncMock()):
        response=TestClient(server.app).post("/api/chat",json={"message":prompt},headers={"X-FRIDAY-API-Key":OWNER})
    assert response.status_code==200,response.text
    return response.json(),calls


def test_explicit_resolved_selection_and_legacy_produced_selection():
    result,calls=invoke(RESOLVED,forecast())
    assert result["metadata"]["specialist_result_confirmed"]
    assert "Latest stored resolved Futuris forecast fixture-f1" in result["reply"]
    assert "Recorded outcome: 4" in result["reply"]
    assert calls==[("GET","futuris.invalid","/v1/friday/forecasts/latest",{"resolved_only":"true"})]
    result,calls=invoke(PRODUCED,forecast("latest_produced_by_as_of","active","pending","not_evaluated"))
    assert result["metadata"]["specialist_result_confirmed"]
    assert "Resolution: pending" in result["reply"]
    assert calls==[("GET","futuris.invalid","/v1/friday/forecasts/latest",{})]


def test_wrong_selector_and_impossible_lifecycle_never_confirmed():
    for payload in (forecast("latest_produced_by_as_of"),
                    forecast(state="active"),
                    forecast(state="active",resolution="recorded"),
                    forecast(state="resolved",resolution="pending"),
                    forecast(state="resolved",resolution="missing",evaluation="recorded")):
        result,calls=invoke(RESOLVED,payload)
        assert not result["metadata"]["specialist_result_confirmed"]
        assert "Recorded outcome:" not in result["reply"]
        assert len(calls)==1 and calls[0][0]=="GET"
    # Even the default produced read must not attach an outcome to an active forecast.
    result,calls=invoke(PRODUCED,forecast("latest_produced_by_as_of","active"))
    assert not result["metadata"]["specialist_result_confirmed"]
    assert "contradicts" in result["reply"]


def test_partial_evidence_and_unavailable_retry_is_never_a_new_forecast():
    for resolution,evaluation in (("missing","not_evaluated"),("inconsistent","inconsistent"),("recorded","inconsistent")):
        result,calls=invoke(RESOLVED,forecast(resolution=resolution,evaluation=evaluation))
        assert result["metadata"]["partial_evidence"] and not result["metadata"]["specialist_result_confirmed"]
        assert "Prediction: 3" in result["reply"]
        assert len(calls)==1
        if resolution!="recorded": assert "Recorded outcome:" not in result["reply"]
        if evaluation!="recorded": assert "Absolute error:" not in result["reply"]
    for code in (404,503):
        result,calls=invoke(RESOLVED,{"status":"unavailable"},code)
        assert not result["metadata"]["specialist_result_confirmed"]
        assert len(calls)==1 and calls[0][-1]=={"resolved_only":"true"}
    result,calls=invoke(RESOLVED,{"status":"no_completed_forecast","selection":"latest_resolved_by_as_of","forecast":None,"prediction_is_not_authorization":True,"executable_commands":[]})
    assert "no stored resolved forecast available" in result["reply"]
    assert not result["metadata"]["specialist_result_confirmed"] and len(calls)==1
    result,calls=invoke(RESOLVED,forecast())
    assert result["metadata"]["specialist_result_confirmed"] and len(calls)==1


def test_positive_mutation_conflict_never_calls_futuris():
    result,calls=invoke(RESOLVED+" Then create a forecast.",forecast())
    assert not result["metadata"]["success"]
    assert calls==[]
