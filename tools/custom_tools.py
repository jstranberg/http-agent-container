"""
Custom tools for the HTTP agent following Strands SDK documentation.
"""

from datetime import datetime
from typing import Optional
from strands import tool


@tool
def get_current_date() -> str:
    """
    Get the current date and time.
    
    Returns:
        Current date and time in ISO format
    """
    return datetime.now().isoformat()


@tool
def get_weather(location: str, unit: str = "celsius") -> str:
    """
    Get weather information for a specific location.
    This is a mock implementation for demonstration.
    
    Args:
        location: The city or location to get weather for
        unit: Temperature unit, either 'celsius' or 'fahrenheit'
    
    Returns:
        Weather information as a string
    """
    # Mock weather data - replace with actual API call
    mock_weather = {
        "seattle": {"temp": 15, "condition": "cloudy"},
        "new york": {"temp": 22, "condition": "sunny"},
        "london": {"temp": 18, "condition": "rainy"},
        "tokyo": {"temp": 25, "condition": "clear"},
    }
    
    location_lower = location.lower()
    weather = mock_weather.get(location_lower, {"temp": 20, "condition": "unknown"})
    
    if unit == "fahrenheit":
        temp = (weather["temp"] * 9/5) + 32
        unit_symbol = "°F"
    else:
        temp = weather["temp"]
        unit_symbol = "°C"
    
    return f"Weather in {location}: {temp}{unit_symbol}, {weather['condition']}"


@tool
def calculate_sum(numbers: list[float]) -> float:
    """
    Calculate the sum of a list of numbers.
    
    Args:
        numbers: List of numbers to sum
    
    Returns:
        The sum of all numbers
    """
    return sum(numbers)


@tool
def search_database(query: str, limit: int = 10) -> list[dict]:
    """
    Search a mock database for items matching the query.
    
    Args:
        query: Search query string
        limit: Maximum number of results to return
    
    Returns:
        List of matching items
    """
    # Mock database search - replace with actual database query
    mock_results = [
        {"id": 1, "title": "Introduction to Strands Agents", "type": "documentation"},
        {"id": 2, "title": "AgentCore Deployment Guide", "type": "guide"},
        {"id": 3, "title": "Building Tools with Strands SDK", "type": "tutorial"},
    ]
    
    # Simple filter based on query
    results = [
        item for item in mock_results 
        if query.lower() in item["title"].lower()
    ]
    
    return results[:limit]