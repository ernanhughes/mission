import httpx
import pytest

from mission_control.harness_worker_results import retained_result_getter
from mission_control.harness_cultivation import (
    _worker_cost_settlement,
    validate_harness_probe_worker_result,
    worker_model_identity_errors,
)


def _successful_worker_result():
    model = "opencode-go/deepseek-v4.1-flash"
    return {
        "schema": "worker.work-result.v1", "request_id": "wrq_" + "a" * 32,
        "status": "AWAITING_ACCEPTANCE",
        "execution": {"backend": "model", "model": model},
        "model_execution": {
            "status": "SUCCEEDED", "execution_id": "worker-execution-123456",
            "requested": {"route": "default_deepseek_go",
                          "policy": "harness.cultivation.generator", "model": model},
            "model": model,
            "observed": {"provider": "opencode-go", "model": "deepseek-v4.1-flash",
                         "id": model, "family": "deepseek",
                         "family_source": "verified_mapping"},
        },
        "output": {"candidates": []},
    }


def test_worker_model_identity_requires_exact_route_policy_and_canonical_identity():
    result = _successful_worker_result()
    args = {"request_id": result["request_id"], "route": "default_deepseek_go",
            "policy": "harness.cultivation.generator"}
    assert worker_model_identity_errors(result, **args) == []

    cases = [
        ("wrong canonical identity but correct family", {"observed": {"id": "other/deepseek-v4.1-flash",
             "model": "deepseek-v4.1-flash", "family": "deepseek", "family_source": "verified_mapping"}}),
        ("missing canonical identity", {"observed": {"model": "deepseek-v4.1-flash",
             "family": "deepseek", "family_source": "verified_mapping"}}),
        ("contradictory short name", {"observed": {"id": "opencode-go/deepseek-v4.1-flash",
             "model": "other", "family": "deepseek", "family_source": "verified_mapping"}}),
        ("wrong requested route", {"requested": {"route": "default_luna_go",
             "policy": "harness.cultivation.generator", "model": "opencode-go/deepseek-v4.1-flash"}}),
        ("missing requested route evidence", {"requested": {"policy": "harness.cultivation.generator",
             "model": "opencode-go/deepseek-v4.1-flash"}}),
        ("wrong requested policy", {"requested": {"route": "default_deepseek_go",
             "policy": "harness.cultivation.evaluator", "model": "opencode-go/deepseek-v4.1-flash"}}),
    ]
    for label, change in cases:
        mutated = {**result, "model_execution": {**result["model_execution"],
                                                   **{key: value for key, value in change.items()
                                                      if key != "observed" and key != "requested"},
                                                   **({"observed": change["observed"]}
                                                      if "observed" in change else {}),
                                                   **({"requested": change["requested"]}
                                                      if "requested" in change else {})}}
        assert worker_model_identity_errors(mutated, **args), label

    assert worker_model_identity_errors(result, **{**args, "request_id": "wrq_" + "b" * 32})
    failed = {**result, "model_execution": {**result["model_execution"], "status": "FAILED"}}
    assert worker_model_identity_errors(failed, **args)


def test_harness_probe_validator_rejects_bad_identity_correlation_status_and_output():
    result = _successful_worker_result()
    args = {"request_id": result["request_id"], "route": "default_deepseek_go",
            "policy": "harness.cultivation.generator",
            "canonical_model_id": "opencode-go/deepseek-v4.1-flash"}
    valid_probe = {**result, "output": '{"probe":"ready"}'}
    output, errors = validate_harness_probe_worker_result(valid_probe, **args)
    assert output == {"probe": "ready"} and errors == []

    bad_cases = [
        {**valid_probe, "model_execution": {**result["model_execution"], "observed": {
            **result["model_execution"]["observed"], "id": "other/deepseek-v4.1-flash"}}},
        {**valid_probe, "model_execution": {**result["model_execution"], "requested": {
            **result["model_execution"]["requested"], "route": "default_luna_go"}}},
        {**valid_probe, "model_execution": {**result["model_execution"], "requested": {
            **result["model_execution"]["requested"], "policy": "harness.cultivation.evaluator"}}},
        {**valid_probe, "request_id": "wrq_" + "b" * 32},
        {**valid_probe, "model_execution": {**result["model_execution"], "status": "FAILED"}},
        {**valid_probe, "output": '{"probe":"ready","extra":true}'},
        {**valid_probe, "output": "not-json"},
    ]
    for bad in bad_cases:
        _, errors = validate_harness_probe_worker_result(bad, **args)
        assert errors


def test_missing_usage_and_billing_stays_reserved_upper_bound_not_a_bill():
    no_usage_or_cost = {"model_execution": {"status": "SUCCEEDED"}}
    settlement = _worker_cost_settlement(no_usage_or_cost, 0.5)
    assert settlement == {
        "status": "settle", "allowance_equivalent_cost_usd": 0.5,
        "cost_basis": "reserved_upper_bound_unknown", "actual_billed_cost_usd": None,
        "provider_billing_status": "unknown",
    }
    estimated = {"model_execution": {"cost": {
        "amount": 0.00004065, "currency": "USD", "kind": "estimated", "status": "known"}}}
    settlement = _worker_cost_settlement(estimated, 0.5)
    assert settlement["allowance_equivalent_cost_usd"] == 0.00004065
    assert settlement["actual_billed_cost_usd"] is None
    assert settlement["provider_billing_status"] == "unknown"


def test_retained_result_getter_sends_key_only_to_loopback_and_binds_identity():
    seen = []
    request_id = "wrq_" + "a" * 32
    result = {"schema": "worker.work-result.v1", "request_id": request_id,
              "status": "AWAITING_ACCEPTANCE", "output": {"synthetic": True}}
    body = {"schema": "worker.harness-result-retention.v1", "request_id": request_id,
            "operation_id": "envelope-12345678", "authorization_id": "authorization-12345678",
            "reservation_id": "reservation-12345678", "result_sha256": "a" * 64,
            "result": result}

    def handle(request):
        seen.append(request)
        return httpx.Response(200, json=body)

    get_result = retained_result_getter(
        base_url="http://127.0.0.1:7317", key="synthetic-test-key-long-enough-123456",
        transport=httpx.MockTransport(handle),
    )
    recovered = get_result(request_id=request_id, operation_id="envelope-12345678",
                           authorization_id="authorization-12345678",
                           reservation_id="reservation-12345678")
    assert recovered["result"] == result
    assert seen[0].url.path == f"/v1/harness/results/{request_id}"
    assert seen[0].headers["x-worker-harness-retention-key"] == "synthetic-test-key-long-enough-123456"


def test_retained_result_getter_rejects_non_loopback_and_mismatched_identity():
    with pytest.raises(ValueError, match="only to loopback"):
        retained_result_getter(base_url="http://worker.example", key="x" * 32)
    with pytest.raises(ValueError, match="only to loopback"):
        retained_result_getter(base_url="http://localhost:7317", key="x" * 32)
    request_id = "wrq_" + "b" * 32
    body = {"schema": "worker.harness-result-retention.v1", "request_id": request_id,
            "operation_id": "different-operation", "authorization_id": "different-authorization",
            "reservation_id": "reservation-12345678",
            "result_sha256": "b" * 64,
            "result": {"schema": "worker.work-result.v1", "request_id": request_id}}
    get_result = retained_result_getter(
        base_url="http://127.0.0.1:7317", key="synthetic-test-key-long-enough-123456",
        transport=httpx.MockTransport(lambda _request: httpx.Response(200, json=body)),
    )
    assert get_result(request_id=request_id, operation_id="envelope-12345678",
                      authorization_id="authorization-12345678",
                      reservation_id="reservation-12345678") is None
