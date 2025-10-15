from fastmcp import FastMCP
import httpx

mcp = FastMCP("weather")

BASE_URL = "https://api.open-meteo.com/v1/forecast"

@mcp.tool()
async def get_weather(location: str) -> dict:
    """
    Get current weather for a given location.
    
    Fetches weather info for the specified location using Open-Meteo.
    Supports city names (via geocoding) or lat/lon pairs.
    
    Args:
        location: The city name or location to get weather for
        
    Returns:
        Dictionary containing weather information including temperature, windspeed, and time
    """
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={location}"
        async with httpx.AsyncClient() as client:
            geo_response = await client.get(geo_url)
            geo_data = geo_response.json()

        if not geo_data.get("results"):
            return {"error": f"Location '{location}' not found."}

        lat = geo_data["results"][0]["latitude"]
        lon = geo_data["results"][0]["longitude"]

        params = {
            "latitude": lat,
            "longitude": lon,
            "current_weather": True
        }

        async with httpx.AsyncClient() as client:
            weather_response = await client.get(BASE_URL, params=params)
            data = weather_response.json()

        current = data.get("current_weather", {})
        if not current:
            return {"error": "Weather data unavailable."}

        return {
            "location": location,
            "latitude": lat,
            "longitude": lon,
            "temperature": f"{current['temperature']} °C",
            "windspeed": f"{current['windspeed']} km/h",
            "time": current["time"]
        }

    except Exception as e:
        return {"error": str(e)}


if __name__ == "__main__":
    mcp.run()
