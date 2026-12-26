import json, ssl, unittest
from types import SimpleNamespace
from demo_account_read_only import read_demo_account, DemoReadUnavailable, HOST, PATH

CFG=SimpleNamespace(TRADING_MODE="TESTNET", LIVE_TRADING_ENABLED=False)
ACCOUNT={"multiAssetsMargin":False,"totalWalletBalance":"100.00","totalUnrealizedProfit":"4.00",
 "totalMarginBalance":"104.00","assets":[{"asset":"USDT","walletBalance":"100.00",
 "marginBalance":"104.00","unrealizedProfit":"4.00"}],
 "positions":[{"symbol":"BTCUSDT","positionSide":"BOTH","positionAmt":"0"}]}
class Response:
 def __init__(self,payload,status): self.payload=payload;self.status=status
 def getheader(self,name):return None
 def read(self,n):return json.dumps(self.payload).encode()
 def close(self):pass
class Tests(unittest.TestCase):
 def run_read(self,payload=ACCOUNT,status=200,**overrides):
  calls=[]
  class Connection:
   def request(self,method,path,headers):
    calls.append((method,path,headers))
   def getresponse(self):return Response(payload,status)
   def close(self):pass
  def factory(host,port,timeout,context):
   self.assertEqual((host,port,timeout),(HOST,443,5))
   self.assertTrue(context.check_hostname);self.assertEqual(context.verify_mode,ssl.CERT_REQUIRED)
   return Connection()
  opts=dict(api_key="fixture-key",secret_key="fixture-secret",config=CFG,environment="demo",
            credential_scope_verified=True,connection_factory=factory)
  reader=overrides.pop('reader',read_demo_account)
  opts.update(overrides)
  try:result=reader(**opts)
  except DemoReadUnavailable as exc:
   self.last_error=(exc.reason,exc.http_status)
   self.last_scope=exc.scope_evidence
   return None,calls
  return result,calls
 def test_exact_get_and_attestation(self):
  result,calls=self.run_read()
  self.assertEqual(len(calls),1);self.assertEqual(calls[0][0],"GET")
  self.assertTrue(calls[0][1].startswith(PATH+"?timestamp="))
  self.assertEqual(result["balance"],100);self.assertEqual(result["equity_decimal"],"104.00")
 def test_scope_before_connection(self):
  for opts in ({"environment":"live"},{"credential_scope_verified":False},
               {"config":SimpleNamespace(TRADING_MODE="LIVE",LIVE_TRADING_ENABLED=True)},
               {"key_type":"rsa"},{"key_type":"ed25519"},{"api_key":""}):
   self.assertEqual(self.run_read(**opts),(None,[]))
 def test_redirect_and_error_no_retry(self):
  for status in (301,401,403,429,500):
   result,calls=self.run_read(status=status);self.assertIsNone(result);self.assertEqual(len(calls),1)
   self.assertEqual(self.last_error,("DEMO_HTTP_REJECTED",status))
 def test_invalid_scope_rejected(self):
  for payload in ({**ACCOUNT,"multiAssetsMargin":True},{**ACCOUNT,"totalWalletBalance":"999"},
                  {**ACCOUNT,"positions":[{"symbol":"BTCUSDT","positionSide":"LONG","positionAmt":"1"}]}):
   self.assertIsNone(self.run_read(payload)[0])
   self.assertEqual(self.last_error,("DEMO_ACCOUNT_SCOPE_UNVERIFIED",200))
 def test_unreconciled_equity_withheld(self):
  result,_=self.run_read({**ACCOUNT,"totalMarginBalance":"500"})
  self.assertEqual(result["balance"],100);self.assertNotIn("equity_decimal",result)

 def test_ed25519_exact_signed_query(self):
  import base64
  from urllib.parse import parse_qs
  from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
  key=Ed25519PrivateKey.generate()
  result,calls=self.run_read(key_type="ed25519",private_key=key,secret_key=None)
  self.assertEqual(result["balance"],100)
  query=calls[0][1].split("?",1)[1]
  body,sig=query.rsplit("&signature=",1)
  signature=base64.b64decode(parse_qs(query)["signature"][0])
  key.public_key().verify(signature,body.encode())

 def test_invalid_json_shape_is_content_free(self):
  result,calls=self.run_read(["private-fixture-body"])
  self.assertIsNone(result);self.assertEqual(len(calls),1)
  self.assertEqual(self.last_error,("DEMO_RESPONSE_SCHEMA_INVALID",200))
 def test_transport_error_is_content_free_and_not_retried(self):
  calls=[]
  def factory(*args,**kwargs):
   calls.append(True);raise TimeoutError("sensitive fixture URL and credential")
  result,_=self.run_read(connection_factory=factory)
  self.assertIsNone(result);self.assertEqual(calls,[True])
  self.assertEqual(self.last_error,("DEMO_TRANSPORT_TIMEOUT",None))

 def test_body_timeout_after_status_preserves_only_status(self):
  calls=[]
  class Timed(Response):
   def read(self,n):raise TimeoutError("fixture private data")
  class Connection:
   def request(self,*a,**k):calls.append(True)
   def getresponse(self):return Timed({},200)
   def close(self):pass
  result,_=self.run_read(connection_factory=lambda *a,**k:Connection())
  self.assertIsNone(result);self.assertEqual(calls,[True])
  self.assertEqual(self.last_error,("DEMO_TRANSPORT_TIMEOUT",200))

 def test_scope_diagnostics_no_raw_account_payload(self):
  scenarios=[
   ({**ACCOUNT,"multiAssetsMargin":True},"MULTI_ASSET_MODE","USD_MULTI_ASSET_VALUATION_DOCUMENTED"),
   ({**ACCOUNT,"positions":[{"symbol":"BTCUSDT","positionSide":"LONG","positionAmt":"1"}]},"ONE_WAY_ROW_SCOPE_UNVERIFIED","USDT_SINGLE_ASSET_WALLET_SCHEMA"),
   ({**ACCOUNT,"positions":[]},"ONE_WAY_ROW_SCOPE_UNVERIFIED","USDT_SINGLE_ASSET_WALLET_SCHEMA"),
   ({**ACCOUNT,"assets":[{"asset":"USDT","walletBalance":"100"},{"asset":"BNB","walletBalance":"1"}]},"NON_USDT_WALLET_NONZERO","UNVERIFIED"),
   ({**ACCOUNT,"totalWalletBalance":"999"},"WALLET_TOTAL_UNVERIFIED","UNVERIFIED"),
  ]
  for payload,reason,currency in scenarios:
   result,calls=self.run_read(payload)
   self.assertIsNone(result);self.assertEqual(len(calls),1)
   self.assertEqual(self.last_error,("DEMO_ACCOUNT_SCOPE_UNVERIFIED",200))
   self.assertIn(reason,self.last_scope["reason_codes"])
   self.assertEqual(self.last_scope["currency_schema"],currency)
   self.assertFalse(self.last_scope["wallet_amount_provided"])
   self.assertFalse(self.last_scope["equity_amount_provided"])
   self.assertNotIn("BTCUSDT",json.dumps(self.last_scope))

 def test_independent_capabilities_wallet_does_not_attest_positions(self):
  from demo_account_read_only import read_demo_account_capabilities
  for rows in ([],None,[{"symbol":"BTCUSDT","positionSide":"LONG","positionAmt":"1"}],
               [{"symbol":"BTCUSDT","positionSide":"BOTH","positionAmt":"bad"}],
               [{"symbol":"ETHUSDC","positionSide":"BOTH","positionAmt":"1"}]):
   payload={**ACCOUNT,"positions":rows}
   result,calls=self.run_read(payload,reader=read_demo_account_capabilities)
   self.assertEqual(len(calls),1)
   self.assertEqual(result["wallet"]["amount_decimal"],"100.00")
   self.assertEqual(result["equity"]["amount_decimal"],"104.00")
   self.assertIsNone(result["positions"])
   self.assertFalse(result["account_structure"]["account_position_mode_verified"])
   self.assertIsNone(self.run_read(payload)[0])
 def test_independent_capabilities_wallet_scope_strict_and_equity_optional(self):
  from demo_account_read_only import read_demo_account_capabilities
  for payload in ({**ACCOUNT,"multiAssetsMargin":True},{**ACCOUNT,"totalWalletBalance":"999"},
                  {**ACCOUNT,"assets":[{"asset":"USDT","walletBalance":"100"},{"asset":"BNB","walletBalance":"1"}]}):
   result,_=self.run_read(payload,reader=read_demo_account_capabilities)
   self.assertIsNone(result["wallet"]);self.assertIsNone(result["equity"])
  result,_=self.run_read({**ACCOUNT,"totalMarginBalance":"999"},reader=read_demo_account_capabilities)
  self.assertIsNotNone(result["wallet"]);self.assertIsNone(result["equity"])
  self.assertEqual(result["positions"]["count"],0)
 def test_capabilities_reject_unobserved_or_wrong_scope(self):
  from demo_account_capabilities import build_demo_account_capabilities
  from demo_risk_evidence import DEMO_ORIGIN
  self.assertIsNone(build_demo_account_capabilities(ACCOUNT,config=CFG,base_url=DEMO_ORIGIN,environment="demo"))
  from demo_account_read_only import read_demo_account_capabilities
  self.assertEqual(self.run_read(reader=read_demo_account_capabilities,credential_scope_verified=False),(None,[]))

 def test_friday_consumer_returns_only_requested_capability(self):
  from pathlib import Path
  import sys
  from datetime import datetime,timezone,timedelta
  sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"FRIDAY/src"))
  from friday.api.stratex_demo_capability_read import select_demo_capability
  from demo_account_read_only import read_demo_account_capabilities
  result,_=self.run_read({**ACCOUNT,"positions":[]},reader=read_demo_account_capabilities)
  now=datetime.now(timezone.utc)
  for requested in ("wallet","equity"):
   selected=select_demo_capability(result,requested,authenticated_receipt=True,now=now)
   self.assertEqual(selected["requested_capability"],requested)
   self.assertEqual(set(selected),{"requested_capability","demo_only","venue","observed_at","value"})
   self.assertEqual(selected["value"],result[requested])
  self.assertIsNone(select_demo_capability(result,"positions",authenticated_receipt=True,now=now))
  self.assertIsNone(select_demo_capability(result,"wallet",authenticated_receipt=False,now=now))
  self.assertIsNone(select_demo_capability(result,"wallet",authenticated_receipt=True,now=now+timedelta(seconds=121)))
  self.assertIsNone(select_demo_capability({"total_balance":100},"wallet",authenticated_receipt=True,now=now))
  self.assertIsNone(select_demo_capability({**result,"wallet":result["equity"]},"wallet",authenticated_receipt=True,now=now))
  self.assertIsNone(select_demo_capability({**result,"account_structure":{**result["account_structure"],"account_mode":"MULTI_ASSET"}},"wallet",authenticated_receipt=True,now=now))
  all_caps,_=self.run_read(reader=read_demo_account_capabilities)
  selected=select_demo_capability(all_caps,"positions",authenticated_receipt=True,now=datetime.now(timezone.utc))
  self.assertEqual(selected["value"]["count"],0)
  self.assertFalse(selected["value"]["account_position_mode_verified"])

  zero={**ACCOUNT,"totalWalletBalance":"0.00000000","totalUnrealizedProfit":"0.00000000","totalMarginBalance":"0.00000000",
        "assets":[{"asset":"USDT","walletBalance":"0.00000000","unrealizedProfit":"0.00000000","marginBalance":"0.00000000"}]}
  zero_caps,_=self.run_read(zero,reader=read_demo_account_capabilities)
  self.assertEqual(select_demo_capability(zero_caps,"wallet",authenticated_receipt=True,now=datetime.now(timezone.utc))["value"]["amount_decimal"],"0.00000000")

 def test_separate_domain_signed_encrypted_slot(self):
  from pathlib import Path
  import sys
  from datetime import datetime,timezone,timedelta
  sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"FRIDAY/src"))
  from friday.api.stratex_demo_capability_sealed import seal,open_receipt,DemoReceiptSlot,ReceiptInvalid,VERSION
  from demo_account_read_only import read_demo_account_capabilities
  from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
  from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
  signer=Ed25519PrivateKey.generate(); recipient=X25519PrivateKey.generate()
  clock=[datetime.now(timezone.utc)];mono=[10.]
  data,_=self.run_read({**ACCOUNT,"positions":[]},reader=read_demo_account_capabilities)
  clock[0]=datetime.fromisoformat(data["observed_at"])
  raw=seal(data,signer,recipient.public_key(),clock[0])
  envelope=json.loads(raw);self.assertEqual(envelope["version"],VERSION)
  self.assertNotIn(b"amount_decimal",raw);self.assertNotIn(b"account_structure",raw)
  disabled=DemoReceiptSlot()
  with self.assertRaisesRegex(ReceiptInvalid,"DEMO_RECEIPT_DISABLED"):disabled.accept(raw)
  self.assertIsNone(disabled.read("wallet",owner_scope_verified=True))
  slot=DemoReceiptSlot(enabled=True,signer=signer.public_key(),recipient=recipient,clock=lambda:clock[0],monotonic=lambda:mono[0])
  slot.accept(raw)
  self.assertIsNone(slot.read("wallet"));self.assertIsNone(slot.read("positions",owner_scope_verified=True))
  self.assertEqual(slot.read("wallet",owner_scope_verified=True)["value"]["amount_decimal"],"100.00")
  self.assertEqual(slot.read("equity",owner_scope_verified=True)["value"]["amount_decimal"],"104.00")
  with self.assertRaisesRegex(ReceiptInvalid,"REPLAYED_DEMO_RECEIPT"):slot.accept(raw)
  with self.assertRaisesRegex(ReceiptInvalid,"INVALID_DEMO_RECEIPT"):
   open_receipt(raw,Ed25519PrivateKey.generate().public_key(),recipient,clock[0])
  with self.assertRaisesRegex(ReceiptInvalid,"INVALID_DEMO_RECEIPT"):
   open_receipt(raw,signer.public_key(),X25519PrivateKey.generate(),clock[0])
  for field,value in (("version","stratex.aggregate.sealed.v1"),("signature","A"*88),("ciphertext","A"*32)):
   altered=json.dumps({**envelope,field:value}).encode()
   with self.assertRaisesRegex(ReceiptInvalid,"INVALID_DEMO_RECEIPT"):
    open_receipt(altered,signer.public_key(),recipient,clock[0])
  # Even a correctly pinned signer with the legacy aggregate domain is rejected.
  from friday.api.stratex_demo_capability_sealed import canonical,b64
  signed={k:v for k,v in envelope.items() if k!='signature'}
  wrong_domain=canonical({**signed,'signature':b64(signer.sign(b'FRIDAY/Stratex/stored-aggregate/receipt/v1\x00sig\x00'+canonical(signed)))})
  with self.assertRaisesRegex(ReceiptInvalid,'INVALID_DEMO_RECEIPT'):
   open_receipt(wrong_domain,signer.public_key(),recipient,clock[0])
  # Fresh authenticated payload cannot assert a contradictory wallet/position proof.
  for forged in ({**data,"wallet":data["equity"]},{**data,"positions":{"count":0,"evidence":"observed_one_way_usdt_position_rows","account_position_mode_verified":False}},
                 {**data,"account_structure":{**data["account_structure"],"reason_codes":["WALLET_TOTAL_UNVERIFIED"]}},
                 {**data,"raw_payload":"private fixture"}):
   with self.assertRaisesRegex(ReceiptInvalid,"INVALID_DEMO_RECEIPT"):
    seal(forged,signer,recipient.public_key(),clock[0])
  mono[0]+=61
  self.assertIsNone(slot.read("wallet",owner_scope_verified=True))
  clock[0]+=timedelta(seconds=1)
  restarted=DemoReceiptSlot(enabled=True,signer=signer.public_key(),recipient=recipient,clock=lambda:clock[0],monotonic=lambda:mono[0])
  with self.assertRaisesRegex(ReceiptInvalid,"STALE_DEMO_RECEIPT"):restarted.accept(raw)
  clock[0]+=timedelta(seconds=60)
  with self.assertRaisesRegex(ReceiptInvalid,"STALE_DEMO_RECEIPT"):
   open_receipt(raw,signer.public_key(),recipient,clock[0])
