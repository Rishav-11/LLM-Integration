import httpx


def calculator(a: float, b: float, operator: str) -> float:
    """Apply +, -, *, /, % or ** to two numbers."""
    if operator == "+":
        return a + b
    if operator == "-":
        return a - b
    if operator == "*":
        return a * b
    if operator == "/":
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
    if operator == "%":
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a % b
    if operator == "**":
        return a ** b
    raise ValueError(f"Unsupported operator: {operator}")


def currency_converter(amount: float, from_currency: str, to_currency: str) -> dict:
    """Convert an amount using the latest daily reference rate."""
    source = from_currency.strip().upper()
    target = to_currency.strip().upper()

    if source == target:
        return {"amount": amount, "from": source, "to": target, "rate": 1.0, "result": amount}

    response = httpx.get(
        "https://api.frankfurter.dev/v1/latest",
        params={"base": source, "symbols": target},
        timeout=10,
        follow_redirects=True,
    )
    if response.status_code in (400, 404, 422):
        raise ValueError(f"Unsupported currency: {source} or {target}")
    response.raise_for_status()

    rate = response.json().get("rates", {}).get(target)
    if rate is None:
        raise ValueError(f"No rate found for {source} to {target}")

    return {
        "amount": amount,
        "from": source,
        "to": target,
        "rate": rate,
        "result": round(amount * rate, 2),
    }


WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Freezing fog",
    51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
    56: "Light freezing drizzle", 57: "Freezing drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain",
    66: "Light freezing rain", 67: "Freezing rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains",
    80: "Light showers", 81: "Showers", 82: "Violent showers",
    85: "Light snow showers", 86: "Heavy snow showers",
    95: "Thunderstorm", 96: "Thunderstorm with light hail",
    99: "Thunderstorm with heavy hail",
}


def current_weather(city: str) -> dict:
    """Get the current weather for a city."""
    geo = httpx.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
        timeout=10,
    )
    geo.raise_for_status()
    places = geo.json().get("results")
    if not places:
        raise ValueError(f"City not found: {city}")
    place = places[0]

    weather = httpx.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
        },
        timeout=10,
    )
    weather.raise_for_status()
    current = weather.json()["current"]

    return {
        "city": place["name"],
        "country": place.get("country"),
        "condition": WEATHER_CODES.get(current["weather_code"], "Unknown"),
        "temperature_c": current["temperature_2m"],
        "humidity_percent": current["relative_humidity_2m"],
        "wind_speed_kmh": current["wind_speed_10m"],
    }


FUNCTIONS = {
    "calculator": calculator,
    "currency_converter": currency_converter,
    "current_weather": current_weather,
    }

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Do basic arithmetic on two numbers.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "The first number."},
                    "b": {"type": "number", "description": "The second number."},
                    "operator": {
                        "type": "string",
                        "enum": ["+", "-", "*", "/", "%", "**"],
                        "description": "The operator to apply.",
                    },
                },
                "required": ["a", "b", "operator"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "currency_converter",
            "description": "Convert an amount from one currency to another.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number", "description": "The amount to convert."},
                    "from_currency": {"type": "string", "description": "3-letter code, e.g. USD."},
                    "to_currency": {"type": "string", "description": "3-letter code, e.g. INR."},
                },
                "required": ["amount", "from_currency", "to_currency"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "current_weather",
            "description": "Get the current weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "City name, e.g. Delhi."},
                },
                "required": ["city"],
            },
        },
    },
]