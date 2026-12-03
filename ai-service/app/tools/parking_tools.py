from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from app.tools.base import BaseSmartParkTool
from app.tools.client import api_client

class SearchParkingInput(BaseModel):
    query: Optional[str] = Field(None, description="Search term, spot title, landmark, or address")
    city: Optional[str] = Field(None, description="City filter e.g. New Delhi, Mumbai")
    max_price: Optional[float] = Field(None, description="Maximum price per hour filter in INR")

def _sanitize_spot(spot: Dict[str, Any]) -> Dict[str, Any]:
    """Removes oversized base64 image payloads so LLM context stays lean."""
    if isinstance(spot, dict) and isinstance(spot.get("imageUrl"), str) and spot["imageUrl"].startswith("data:"):
        cleaned = dict(spot)
        cleaned["imageUrl"] = None
        return cleaned
    return spot

class SearchParkingTool(BaseSmartParkTool):
    name = "search_parking"
    description = "Search available public parking spots in SmartPark by location, city, or price."
    risk_level = "LOW"
    is_mutation = False
    allowed_roles = ["DRIVER", "OWNER", "ADMIN"]

    async def execute(
        self,
        args: Dict[str, Any],
        user_context: Dict[str, Any],
        authorization: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        params = {}
        query = (args.get("query") or "").strip()
        city = (args.get("city") or "").strip()
        if city:
            params["city"] = city
        if query:
            # Strip trailing ", <city>" if the backend only matches single searchTerm
            if city and query.lower().endswith(f", {city.lower()}"):
                query = query[: -len(city) - 2].strip()
            params["query"] = query
        max_price = args.get("max_price") if args.get("max_price") is not None else args.get("maxPrice")
        if max_price is not None:
            params["maxPrice"] = max_price

        res = await api_client.request(
            method="GET",
            path="/api/parking/nearby",
            params=params,
            authorization=authorization,
            user_context=user_context,
        )

        # If exact locality query returned 0 spots and a city was also specified, broaden to city
        if res.get("success") and isinstance(res.get("data"), list) and len(res["data"]) == 0 and city and query:
            city_params = {"city": city}
            if max_price is not None:
                city_params["maxPrice"] = max_price
            city_res = await api_client.request(
                method="GET",
                path="/api/parking/nearby",
                params=city_params,
                authorization=authorization,
                user_context=user_context,
            )
            if city_res.get("success") and isinstance(city_res.get("data"), list) and len(city_res["data"]) > 0:
                city_res["data"] = [_sanitize_spot(s) for s in city_res["data"]]
                city_res["message"] = (
                    f"No exact spots found in '{query}'. Showing {len(city_res['data'])} available spot(s) in '{city}'."
                )
                return city_res

        if isinstance(res.get("data"), list):
            res["data"] = [_sanitize_spot(s) for s in res["data"]]
        return res

class GetParkingDetailsInput(BaseModel):
    parking_id: int = Field(..., description="Unique ID of the parking spot")

class GetParkingDetailsTool(BaseSmartParkTool):
    name = "get_parking_details"
    description = "Retrieve detailed information about a specific parking spot, including address, capacity, pricing, amenities, and owner contact."
    risk_level = "LOW"
    is_mutation = False
    allowed_roles = ["DRIVER", "OWNER", "ADMIN"]

    async def execute(
        self,
        args: Dict[str, Any],
        user_context: Dict[str, Any],
        authorization: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        parking_id = args.get("parking_id") or args.get("parkingId")
        if not parking_id:
            return {"success": False, "message": "parking_id is required"}

        res = await api_client.request(
            method="GET",
            path=f"/api/parking/{parking_id}",
            authorization=authorization,
            user_context=user_context,
        )
        if isinstance(res.get("data"), dict):
            res["data"] = _sanitize_spot(res["data"])
        return res

class GetOwnerParkingTool(BaseSmartParkTool):
    name = "get_owner_parking"
    description = "Retrieve list of parking spots registered and managed by the authenticated space owner."
    risk_level = "LOW"
    is_mutation = False
    allowed_roles = ["OWNER", "ADMIN"]

    async def execute(
        self,
        args: Dict[str, Any],
        user_context: Dict[str, Any],
        authorization: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        role = user_context.get("role", "DRIVER")
        if role not in ["OWNER", "ADMIN"]:
            return {
                "success": False,
                "statusCode": 403,
                "message": "Access Denied: get_owner_parking requires OWNER or ADMIN role.",
            }

        res = await api_client.request(
            method="GET",
            path="/api/owner/parking",
            authorization=authorization,
            user_context=user_context,
        )
        if isinstance(res.get("data"), list):
            res["data"] = [_sanitize_spot(s) for s in res["data"]]
        return res
