"""Synthetic transport tests: no actual AWS credentials, SDK calls, or mutations."""
from types import ModuleType, SimpleNamespace

import pytest

from sentinel.modules.cloud import aws_read_diagnostics as aws

ACCOUNT = "123456789012"
REGION = "us-east-1"
ONE = "i-0123456789abcdef0"
TWO = "i-0123456789abcdef1"
OTHER = "i-0123456789abcdef2"
SCOPE = aws.AwsDiagnosticScope(ACCOUNT, REGION, (ONE, TWO))


def receipt(**payload):
    return {"ResponseMetadata": {"HTTPStatusCode": 200, "RequestId": "fixture-read-id"}, **payload}


def instance(iid, state="running"):
    return {"InstanceId": iid, "State": {"Name": state}, "PrivateIpAddress": "not returned",
            "Tags": [{"Key": "private", "Value": "not returned"}]}


def status(iid, state="running", system="ok", own="ok"):
    return {"InstanceId": iid, "InstanceState": {"Name": state},
            "SystemStatus": {"Status": system}, "InstanceStatus": {"Status": own}}


class FakeAws:
    def __init__(self):
        self.calls = []
        self.identity = receipt(Account=ACCOUNT, Arn=f"arn:aws:sts::{ACCOUNT}:assumed-role/fixture/session")
        self.inventory = receipt(Reservations=[{"OwnerId": ACCOUNT, "Instances": [instance(ONE), instance(TWO, "stopped")]}])
        self.statuses = receipt(InstanceStatuses=[status(ONE), status(TWO, "stopped", "not-applicable", "not-applicable")])

    def factory(self, service, region):
        self.calls.append(("client", service, region))
        if service == "sts":
            return SimpleNamespace(get_caller_identity=self.get_caller_identity)
        assert service == "ec2"
        return SimpleNamespace(describe_instances=self.describe_instances, describe_instance_status=self.describe_instance_status)

    def get_caller_identity(self):
        self.calls.append(("identity",))
        if isinstance(self.identity, Exception):
            raise self.identity
        return self.identity

    def describe_instances(self, **kwargs):
        self.calls.append(("instances", kwargs))
        if isinstance(self.inventory, Exception):
            raise self.inventory
        return self.inventory

    def describe_instance_status(self, **kwargs):
        self.calls.append(("status", kwargs))
        if isinstance(self.statuses, Exception):
            raise self.statuses
        return self.statuses


def diagnose(fake, ids=None):
    return aws._diagnose(SCOPE, ids, _fixture_client_factory=fake.factory)


def test_scoped_exact_reads_and_no_false_live_evidence():
    fake = FakeAws()
    result = diagnose(fake)
    assert fake.calls == [
        ("client", "sts", REGION), ("identity",), ("client", "ec2", REGION),
        ("instances", {"InstanceIds": [ONE, TWO]}),
        ("status", {"InstanceIds": [ONE, TWO], "IncludeAllInstances": True}),
    ]
    assert result["status"] == "unverified" and result["diagnostic_status"] == "ok"
    assert result["evidence_class"] == "synthetic_fixture"
    assert result["provider_verified"] is False and result["identity_matched"] is True
    assert [r["ec2_status_checks"] for r in result["instances"]] == ["ok", "not_running"]
    assert result["application_health_verified"] is False
    assert "PrivateIpAddress" not in str(result) and "Tags" not in str(result)


@pytest.mark.parametrize("ids", [[], [OTHER], [ONE, ONE], ["*"], ONE, [None], {"ids": [ONE]}])
def test_invalid_or_out_of_scope_request_never_constructs_client(ids):
    fake = FakeAws()
    assert diagnose(fake, ids)["status"] == "denied"
    assert fake.calls == []


def test_wrong_account_does_not_construct_ec2_client():
    fake = FakeAws()
    fake.identity = receipt(Account="000000000000", Arn="arn:aws:sts::000000000000:assumed-role/fixture/session")
    result = diagnose(fake)
    assert result["status"] == "denied"
    assert fake.calls == [("client", "sts", REGION), ("identity",)]
    assert result["instances"] == []


def test_matching_account_but_invalid_arn_is_denied():
    fake = FakeAws()
    fake.identity["Arn"] = "arn:aws:sts::000000000000:assumed-role/fixture/session"
    assert diagnose(fake)["status"] == "denied"
    assert len(fake.calls) == 2


def test_missing_identity_receipt_is_not_verified():
    fake = FakeAws()
    del fake.identity["ResponseMetadata"]
    assert diagnose(fake)["reason"] == "invalid_identity_receipt"
    assert len(fake.calls) == 2


@pytest.mark.parametrize("shape", ["owner", "foreign", "duplicate"])
def test_unexpected_inventory_rows_fail_closed(shape):
    fake = FakeAws()
    owner = "000000000000" if shape == "owner" else ACCOUNT
    ids = [ONE, OTHER] if shape == "foreign" else [ONE, ONE] if shape == "duplicate" else [ONE]
    fake.inventory = receipt(Reservations=[{"OwnerId": owner, "Instances": [instance(i) for i in ids]}])
    result = diagnose(fake)
    assert result["status"] == "denied" and result["instances"] == []
    assert not any(call[0] == "status" for call in fake.calls)


def test_missing_instance_never_widens_status_query():
    fake = FakeAws()
    fake.inventory = receipt(Reservations=[{"OwnerId": ACCOUNT, "Instances": [instance(ONE)]}])
    fake.statuses = receipt(InstanceStatuses=[status(ONE)])
    result = diagnose(fake)
    assert fake.calls[-1] == ("status", {"InstanceIds": [ONE], "IncludeAllInstances": True})
    assert result["missing_instance_ids"] == [TWO]
    assert result["diagnostic_status"] == "partial"
    assert result["provider_verified"] is False


def test_partial_status_failure_cannot_invent_health():
    fake = FakeAws()
    fake.statuses = RuntimeError("secret provider exception")
    result = diagnose(fake)
    assert result["status"] == "partial"
    assert result["instances"][0]["lifecycle_state"] == "running"
    assert result["instances"][0]["ec2_status_checks"] == "unknown"
    assert "secret provider exception" not in str(result)
    assert result["provider_verified"] is False


@pytest.mark.parametrize("row,expected", [
    (status(ONE, system="impaired"), "impaired"),
    (status(ONE, own="insufficient-data"), "unknown"),
    (status(ONE, state="stopping"), "unknown"),
])
def test_status_observation_is_not_always_healthy(row, expected):
    fake = FakeAws()
    fake.statuses = receipt(InstanceStatuses=[row, status(TWO, "stopped", "not-applicable", "not-applicable")])
    result = diagnose(fake)
    assert result["instances"][0]["ec2_status_checks"] == expected


def test_unexpected_status_does_not_publish_any_health_result():
    fake = FakeAws()
    fake.statuses = receipt(InstanceStatuses=[status(ONE), status(OTHER)])
    result = diagnose(fake)
    assert result["status"] == "partial"
    assert result["instances"][0]["ec2_status_checks"] == "unknown"
    assert OTHER not in str(result)


def test_empty_or_paginated_response_cannot_claim_success():
    fake = FakeAws()
    fake.inventory = receipt(Reservations=[])
    assert diagnose(fake)["reason"] == "approved_instances_not_returned"
    fake.inventory = receipt(Reservations=[], NextToken="not followed")
    assert diagnose(fake)["reason"] == "invalid_or_incomplete_instance_receipt"


def test_provider_denial_hides_raw_exception():
    fake = FakeAws()
    exc = RuntimeError("private detail not exposed")
    exc.response = {"Error": {"Code": "UnauthorizedOperation"}}
    fake.inventory = exc
    result = diagnose(fake)
    assert result["status"] == "denied" and result["reason"] == "provider_permission_denied"
    assert "private detail" not in str(result)


def test_provider_unavailable_no_credentials_or_raw_detail_exposed():
    fake = FakeAws()
    fake.identity = RuntimeError("private endpoint details")
    result = diagnose(fake)
    assert result["status"] == "unavailable" and result["provider_verified"] is False
    assert "private endpoint" not in str(result)


def test_disabled_config_fails_before_sdk_discovery(monkeypatch):
    for key in ("AWS_DIAGNOSTICS_EXPECTED_ACCOUNT", "AWS_DIAGNOSTICS_REGION", "AWS_DIAGNOSTICS_ALLOWED_INSTANCE_IDS"):
        monkeypatch.delenv(key, raising=False)
    def unexpected():
        pytest.fail("SDK discovery attempted without scope")
    monkeypatch.setattr(aws, "_sdk_client_factory", unexpected)
    assert aws.read_aws_diagnostics()["status"] == "unconfigured"


@pytest.mark.parametrize("account,region,ids", [
    ("", REGION, ONE), (ACCOUNT, "", ONE), (ACCOUNT, REGION, ""),
    (ACCOUNT, REGION, ONE + "," + ONE), (ACCOUNT, "https://not-aws", ONE),
])
def test_scope_configuration_rejects_blank_invalid_duplicate(account, region, ids):
    with pytest.raises(ValueError):
        aws.AwsDiagnosticScope.from_environment({
            "AWS_DIAGNOSTICS_EXPECTED_ACCOUNT": account,
            "AWS_DIAGNOSTICS_REGION": region,
            "AWS_DIAGNOSTICS_ALLOWED_INSTANCE_IDS": ids,
        })


def test_default_factory_uses_region_and_bounded_sdk_configuration(monkeypatch):
    import sys
    calls = []
    class Session:
        def client(self, service, **kwargs):
            calls.append((service, kwargs))
            return object()
    boto = ModuleType("boto3")
    boto.session = SimpleNamespace(Session=Session)
    core = ModuleType("botocore")
    config = ModuleType("botocore.config")
    config.Config = lambda **kwargs: kwargs
    monkeypatch.setitem(sys.modules, "boto3", boto)
    monkeypatch.setitem(sys.modules, "botocore", core)
    monkeypatch.setitem(sys.modules, "botocore.config", config)
    factory = aws._sdk_client_factory()
    factory("sts", REGION)
    factory("ec2", REGION)
    for service, kwargs in calls:
        assert kwargs["region_name"] == REGION
        assert set(kwargs) == {"region_name", "config"}
        assert kwargs["config"]["ignore_configured_endpoint_urls"] is True
        assert kwargs["config"]["connect_timeout"] == 3
        assert kwargs["config"]["read_timeout"] == 5
        assert kwargs["config"]["retries"]["total_max_attempts"] == 1

def test_approved_subset_requests_only_that_exact_instance():
    fake = FakeAws()
    fake.inventory = receipt(Reservations=[{"OwnerId": ACCOUNT, "Instances": [instance(TWO)]}])
    fake.statuses = receipt(InstanceStatuses=[status(TWO)])
    result = diagnose(fake, [TWO])
    assert fake.calls[-2:] == [
        ("instances", {"InstanceIds": [TWO]}),
        ("status", {"InstanceIds": [TWO], "IncludeAllInstances": True}),
    ]
    assert result["diagnostic_status"] == "ok" and result["provider_verified"] is False
