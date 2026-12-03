import pytest
from app.tools import get_tool, get_all_tools, execute_tool

@pytest.mark.asyncio
async def test_tool_catalog_registration():
    all_tools = get_all_tools()
    expected_tools = [
        "search_parking", "get_parking_details", "get_owner_parking",
        "get_booking", "list_user_bookings", "create_booking", "cancel_booking", "extend_booking",
        "get_wallet_balance", "get_payment_status", "get_refund_status",
        "create_support_ticket", "get_support_ticket"
    ]
    for t_name in expected_tools:
        assert t_name in all_tools
        tool = get_tool(t_name)
        assert tool is not None
        assert tool.name == t_name
        assert hasattr(tool, "risk_level")
        assert hasattr(tool, "allowed_roles")

@pytest.mark.asyncio
async def test_owner_parking_role_restriction():
    # Driver role should be denied from get_owner_parking
    tool = get_tool("get_owner_parking")
    driver_user = {"id": 1, "name": "Driver", "role": "DRIVER"}
    res = await tool.execute(args={}, user_context=driver_user)
    assert res["success"] is False
    assert res["statusCode"] == 403
    assert "Access Denied" in res["message"]

@pytest.mark.asyncio
async def test_unknown_tool_execution():
    res = await execute_tool(
        name="non_existent_tool_xyz",
        args={},
        user_context={"id": 1, "role": "DRIVER"},
    )
    assert res["success"] is False
    assert res["statusCode"] == 404
    assert "not recognized" in res["message"]

@pytest.mark.asyncio
async def test_cancel_booking_tool_metadata():
    tool = get_tool("cancel_booking")
    assert tool.risk_level == "HIGH"
    assert tool.is_mutation is True
    assert tool.idempotent is True
    assert "DRIVER" in tool.allowed_roles

@pytest.mark.asyncio
async def test_create_support_ticket_tool_metadata():
    tool = get_tool("create_support_ticket")
    assert tool.risk_level == "MEDIUM"
    assert tool.is_mutation is True
    assert tool.idempotent is True
