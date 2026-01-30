"""
Restaurant endpoints
"""
from fastapi import APIRouter, HTTPException, status, Query
from typing import Optional

from app.schemas.restaurant import RestaurantSearchParams, RestaurantSearchResponse, RestaurantResponse
from app.services.restaurant_service import restaurant_service

router = APIRouter()


@router.get("/search", response_model=RestaurantSearchResponse)
async def search_restaurants(
    query: Optional[str] = Query(None, description="Search query"),
    cuisine: Optional[str] = Query(None, description="Cuisine type"),
    location: Optional[str] = Query("Washington, DC", description="Location"),
    price_range: Optional[str] = Query(None, description="Price range: budget, moderate, upscale, fine_dining"),
    latitude: Optional[float] = Query(None, description="Latitude for location-based search"),
    longitude: Optional[float] = Query(None, description="Longitude for location-based search"),
    radius_miles: float = Query(5.0, description="Search radius in miles"),
    limit: int = Query(20, le=50, description="Maximum results to return")
):
    """
    Search for restaurants based on various criteria
    """
    restaurants = await restaurant_service.search_restaurants(
        query=query,
        cuisine=cuisine,
        location=location,
        latitude=latitude,
        longitude=longitude,
        price_range=price_range,
        radius_miles=radius_miles,
        limit=limit
    )
    
    return RestaurantSearchResponse(
        restaurants=restaurants,
        total=len(restaurants),
        page=1
    )


@router.get("/{restaurant_id}", response_model=RestaurantResponse)
async def get_restaurant(restaurant_id: str):
    """
    Get detailed information about a specific restaurant
    """
    restaurant = await restaurant_service.get_restaurant_details(restaurant_id)
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    return restaurant


@router.get("/")
async def list_restaurants(
    cuisine: Optional[str] = None,
    location: str = "Washington, DC",
    limit: int = Query(10, le=50)
):
    """
    List restaurants with optional filters
    """
    restaurants = await restaurant_service.search_restaurants(
        cuisine=cuisine,
        location=location,
        limit=limit
    )
    
    return {
        "restaurants": restaurants,
        "total": len(restaurants)
    }
