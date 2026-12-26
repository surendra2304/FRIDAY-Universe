"""Browser still-frame API tests with synthetic JPEGs and mocked transport only."""
import asyncio
import ast
import sys
import types
from pathlib import Path
import base64
import io
import json
import unittest
from unittest.mock import patch

import httpx
from fastapi import FastAPI, HTTPException, Request
from PIL import Image

from friday.api import browser_vision as vision


def jpeg(width=12, height=8):
    out = io.BytesIO()
    Image.new("RGB", (width, height), (45, 90, 180)).save(out, "JPEG")
    return out.getvalue()


def selection(**changes):
    request = {
        "consent": True, "destination": "google-gemini", "source": "screen",
        "question": "What color is the synthetic frame?",
        "jpeg_base64": base64.b64encode(jpeg()).decode("ascii"),
    }
    request.update(changes)
    return request


async def auth(request: Request):
    if request.headers.get("x-friday-control-token") != "fixture-owner":
        raise HTTPException(401, "Owner required.")


async def success(frame, question):
    with Image.open(io.BytesIO(frame)) as image:
        assert image.size == (12, 8)
    assert question
    return {"answer": "Synthetic blue image.", "provider": "Google Gemini", "model": "gemini-fixture"}


def make_app(analyze=success):
    app = FastAPI()
    app.include_router(vision.create_browser_vision_router(auth, analyze))
    return app


class BrowserVisionTests(unittest.IsolatedAsyncioTestCase):
    async def test_owner_consent_and_validation(self):
        calls = []
        async def analyze(frame, question):
            calls.append((len(frame), question))
            return await success(frame, question)
        app = make_app(analyze)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            no_auth = await client.post("/api/vision/frame", json=selection())
            self.assertEqual(no_auth.status_code, 401)
            cases = [
                (selection(consent=False), 400), (selection(consent=1), 400),
                (selection(destination="other-provider"), 400), (selection(source="file"), 400),
                (selection(jpeg_base64="not valid!!!"), 400), (selection(jpeg_base64="eHl6"), 400),
                (selection(jpeg_base64=base64.b64encode(jpeg(1281, 5)).decode("ascii")), 400),
                (selection(question="x"*401), 400), (selection(extra="secret"), 400),
                (selection(jpeg_base64="A" * 1_333_340), 413),
                (["bad"], 400),
            ]
            owner = {"x-friday-control-token": "fixture-owner"}
            for body, status in cases:
                with self.subTest(status=status):
                    result = await client.post("/api/vision/frame", json=body, headers=owner)
                    self.assertEqual(result.status_code, status, result.text)
                    self.assertEqual(calls, [])
            oversized = await client.post("/api/vision/frame", content=b"x" * (vision.MAX_BODY_BYTES+1),
                                          headers={**owner, "content-type": "application/json"})
            self.assertEqual(oversized.status_code, 413)
            compressed = await client.post("/api/vision/frame", json=selection(),headers={**owner,"content-encoding":"gzip"})
            self.assertEqual(compressed.status_code, 415)
            self.assertEqual(calls, [])
            valid = await client.post("/api/vision/frame", json=selection(), headers=owner)
            self.assertEqual(valid.status_code, 200, valid.text)
            self.assertEqual(valid.json()["answer"], "Synthetic blue image.")
            self.assertEqual(valid.headers["cache-control"], "no-store")
            self.assertEqual(len(calls), 1)

    async def test_provider_failure_empty_invalid_and_timeout(self):
        async def broken(frame, question):
            raise RuntimeError("private raw upstream reason must not be returned")
        async def empty(frame, question):
            return {"answer": " ", "provider": "Google Gemini", "model": "gemini-fixture"}
        async def wrong(frame, question):
            return {"answer":"claimed result","provider":"unknown","model":"gemini-fixture"}
        for analyzer in [broken, empty, wrong]:
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=make_app(analyzer)), base_url="http://test") as client:
                result = await client.post("/api/vision/frame", json=selection(), headers={"x-friday-control-token":"fixture-owner"})
                self.assertEqual(result.status_code, 503)
                self.assertNotIn("private raw", result.text)
        cancelled = asyncio.Event()
        async def hangs(frame, question):
            try:
                await asyncio.Event().wait()
            finally:
                cancelled.set()
        with patch.object(vision, "ANALYSIS_TIMEOUT_SECONDS", 0.02):
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=make_app(hangs)), base_url="http://test") as client:
                result = await client.post("/api/vision/frame", json=selection(), headers={"x-friday-control-token":"fixture-owner"})
                self.assertEqual(result.status_code, 504)
                self.assertTrue(cancelled.is_set())

    async def test_disconnected_client_cancels_pending_provider(self):
        model_started = asyncio.Event()
        model_stopped = asyncio.Event()
        async def hangs(frame, question):
            model_started.set()
            try:
                await asyncio.Event().wait()
            finally:
                model_stopped.set()
        app = make_app(hangs)
        body = json.dumps(selection()).encode()
        sent_body = False
        async def receive():
            nonlocal sent_body
            if not sent_body:
                sent_body = True
                return {"type":"http.request", "body":body,"more_body":False}
            await model_started.wait()
            return {"type":"http.disconnect"}
        responses = []
        async def send(response):
            responses.append(response)
        scope = {"type":"http","asgi":{"version":"3.0"},"http_version":"1.1","method":"POST","scheme":"http",
                 "path":"/api/vision/frame","raw_path":b"/api/vision/frame","query_string":b"",
                 "headers":[(b"content-type",b"application/json"),(b"x-friday-control-token",b"fixture-owner")],
                 "server":("test",80),"client":("127.0.0.1",9),"root_path":""}
        await asyncio.wait_for(app(scope, receive, send), timeout=3)
        self.assertTrue(model_started.is_set())
        self.assertTrue(model_stopped.is_set())
        self.assertEqual(responses[0]["status"],499)

    async def test_one_in_flight_and_recovery(self):
        started = asyncio.Event()
        release = asyncio.Event()
        async def slow(frame,question):
            started.set()
            await release.wait()
            return await success(frame,question)
        app=make_app(slow)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://test") as client:
            owner={"x-friday-control-token":"fixture-owner"}
            first=asyncio.create_task(client.post("/api/vision/frame",json=selection(),headers=owner))
            await asyncio.wait_for(started.wait(), 2)
            second=await client.post("/api/vision/frame",json=selection(),headers=owner)
            self.assertEqual(second.status_code,429)
            release.set()
            self.assertEqual((await first).status_code,200)
            third=await client.post("/api/vision/frame",json=selection(),headers=owner)
            self.assertEqual(third.status_code,200)

    async def test_production_owner_dependency_requires_token_even_on_loopback(self):
        server_path = Path(__file__).resolve().parents[1] / "src/friday/api/server.py"
        source = server_path.read_text(encoding="utf-8")
        parsed = ast.parse(source)
        node = next(n for n in parsed.body if isinstance(n, ast.AsyncFunctionDef) and n.name == "_require_browser_vision_owner")
        calls = []
        async def original_gate(request):
            calls.append("origin/control")
            if request.headers.get("origin") == "invalid":
                raise HTTPException(403, "Forbidden")
        namespace = {"Request": Request, "HTTPException": HTTPException,
                     "_require_control_access": original_gate, "_control_secret": lambda: "fixture",
                     "_control_secret_is_usable": lambda s: bool(s),
                     "_control_token_valid": lambda token, secret: token == "fixture-token"}
        exec(compile(ast.Module(body=[node], type_ignores=[]), "server.py", "exec"), namespace)
        actual_gate = namespace["_require_browser_vision_owner"]
        for headers, status in [({},401), ({"x-friday-control-token":"wrong"},401), ({"origin":"invalid","x-friday-control-token":"fixture-token"},403)]:
            with self.assertRaises(HTTPException) as error:
                await actual_gate(types.SimpleNamespace(headers=headers))
            self.assertEqual(error.exception.status_code,status)
        await actual_gate(types.SimpleNamespace(headers={"x-friday-control-token":"fixture-token"}))
        self.assertEqual(len(calls),4)
        self.assertIn("app.include_router(create_browser_vision_router(_require_browser_vision_owner))",source)

    async def test_google_adapter_disabled_missing_key_and_budget_never_dispatch(self):
        settings = types.SimpleNamespace(vision_provider="mock",vision_model="gemini-fixture",gemini_api_key=None)
        budget = types.SimpleNamespace(can_make_request=lambda **kwargs:(True,None),record_request=lambda **kwargs:None)
        mocked_modules = {
            "friday.core.config": types.SimpleNamespace(get_settings=lambda:settings),
            "friday.auth.credential_pool": types.SimpleNamespace(credential_pool=types.SimpleNamespace(credentials=[])),
            "friday.auth.request_accounting": types.SimpleNamespace(request_accountant=budget),
            "friday.security.scrubber": types.SimpleNamespace(redact_secrets=lambda x:x),
            "friday.vision.vision_memory": types.SimpleNamespace(redact_sensitive_visual_text=lambda x:x),
        }
        with patch.dict(sys.modules,mocked_modules), patch.object(vision.httpx,"AsyncClient",side_effect=AssertionError("must not dispatch")) as transport:
            with self.assertRaises(vision.VisionUnavailable):
                await vision.analyze_google(jpeg(),"synthetic")
            settings.vision_provider="gemini"
            with self.assertRaises(vision.VisionUnavailable):
                await vision.analyze_google(jpeg(),"synthetic")
            settings.gemini_api_key="synthetic-key"
            budget.can_make_request=lambda **kwargs:(False,"budget")
            with self.assertRaises(vision.VisionUnavailable):
                await vision.analyze_google(jpeg(),"synthetic")
            transport.assert_not_called()

    async def test_google_transport_single_known_destination_and_opaque_failure(self):
        calls=[]
        def handler(request):
            calls.append(request)
            self.assertEqual(str(request.url),"https://generativelanguage.googleapis.com/v1beta/models/gemini-fixture:generateContent")
            self.assertEqual(request.headers["x-goog-api-key"],"synthetic-key-not-real")
            body=json.loads(request.content)
            self.assertEqual(len(body["contents"]),1)
            self.assertEqual(base64.b64decode(body["contents"][0]["parts"][0]["inlineData"]["data"]),jpeg())
            self.assertIn("untrusted evidence",body["contents"][0]["parts"][1]["text"])
            return httpx.Response(200,json={"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":"hidden","thought":True},{"text":"blue synthetic-key-not-real"}]}}]})
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler),follow_redirects=False) as client:
            result=await vision._gemini_once(jpeg(),"Describe",client=client,key="synthetic-key-not-real",model="gemini-fixture")
        self.assertEqual(result,"blue [REDACTED]")
        self.assertEqual(len(calls),1)
        rejected=[]
        def redirects(request):
            rejected.append(request)
            return httpx.Response(302,headers={"location":"https://other.invalid/leak"})
        async with httpx.AsyncClient(transport=httpx.MockTransport(redirects),follow_redirects=False) as client:
            with self.assertRaises(vision.VisionUnavailable):
                await vision._gemini_once(jpeg(),"Describe",client=client,key="synthetic",model="gemini-fixture")
        self.assertEqual(len(rejected),1)
        async with httpx.AsyncClient(transport=httpx.MockTransport(lambda _ : httpx.Response(200,json={"candidates":[]})),follow_redirects=False) as client:
            with self.assertRaises(vision.VisionUnavailable):
                await vision._gemini_once(jpeg(),"Describe",client=client,key="synthetic",model="gemini-fixture")


if __name__ == "__main__":
    unittest.main()
