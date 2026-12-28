import httpx
import pytest

from farmOS import AsyncFarmClient

HOST = "http://farm.test"


@pytest.mark.anyio
async def test_send_does_not_change_payload():
    def handler(request):
        return httpx.Response(200, json={"data": {}})

    payload = {"id": "123", "attributes": {"name": "Bessie"}}
    async with AsyncFarmClient(HOST, transport=httpx.MockTransport(handler)) as farm:
        await farm.asset.send("animal", payload)

    assert payload == {"id": "123", "attributes": {"name": "Bessie"}}


@pytest.mark.anyio
async def test_send_again_after_connection_error():
    """Sending an update again must still be an update."""
    requests = []

    def handler(request):
        requests.append((request.method, request.url.path))
        if len(requests) == 1:
            raise httpx.ConnectError("Connection lost")
        return httpx.Response(200, json={"data": {}})

    payload = {"id": "123", "attributes": {"name": "Bessie"}}
    async with AsyncFarmClient(HOST, transport=httpx.MockTransport(handler)) as farm:
        with pytest.raises(httpx.ConnectError):
            await farm.asset.send("animal", payload)
        await farm.asset.send("animal", payload)

    assert requests == [("PATCH", "/api/asset/animal/123")] * 2
