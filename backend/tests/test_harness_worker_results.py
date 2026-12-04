import httpx
import pytest

from mission_control.harness_worker_results import retained_result_getter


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
