"""
Weather Checker - A Python tutorial on making API calls with the requests library

This program demonstrates:
- Making HTTP GET requests
- Parsing JSON responses
- Error handling for API calls
- Working with query parameters
- Saving data to JSON files
"""

import requests
import json
from datetime import datetime, date, timedelta


def get_coordinates(city_name):
    """
    Convert a city name to latitude/longitude coordinates using geocoding.

    This function makes an API call to Open-Meteo's geocoding service.

    Args:
        city_name (str): Name of the city to look up

    Returns:
        tuple: (latitude, longitude, city_display_name) or None if not found
    """
    # Step 1: Define the API endpoint (URL)
    geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"

    # Step 2: Create parameters for the request
    # Parameters are sent as key-value pairs in the URL
    params = {
        'name': city_name,  # The city we're searching for
        'count': 1,         # We only need the top result
        'language': 'en',   # Get results in English
        'format': 'json'    # Return data as JSON
    }

    print(f"🔍 Looking up coordinates for '{city_name}'...")

    try:
        # Step 3: Make the HTTP GET request
        # requests.get() sends a request and waits for the response
        # timeout=10 means give up after 10 seconds if no response
        response = requests.get(geocoding_url, params=params, timeout=10)

        # Step 4: Check if the request was successful
        # response.raise_for_status() raises an exception for bad status codes (4xx, 5xx)
        response.raise_for_status()

        # Step 5: Parse the JSON response into a Python dictionary
        # .json() converts the JSON string into Python data structures
        data = response.json()

        # Step 6: Extract the data we need
        # API returns a list of results, we take the first one
        if 'results' in data and len(data['results']) > 0:
            result = data['results'][0]
            latitude = result['latitude']
            longitude = result['longitude']
            display_name = result['name']
            country = result.get('country', 'Unknown')  # .get() provides default if key missing

            print(f"✅ Found: {display_name}, {country}")
            return latitude, longitude, f"{display_name}, {country}"
        else:
            print(f"❌ City '{city_name}' not found. Try a different spelling?")
            return None

    except requests.exceptions.Timeout:
        # This happens when the server takes too long to respond
        print("⏱️  Error: Request timed out. The server is taking too long to respond.")
        return None

    except requests.exceptions.ConnectionError:
        # This happens when you can't reach the server (no internet, server down, etc.)
        print("🌐 Error: Could not connect to the server. Check your internet connection.")
        return None

    except requests.exceptions.HTTPError as e:
        # This happens when the server returns an error status code
        print(f"🚫 HTTP Error: {e}")
        return None

    except requests.exceptions.RequestException as e:
        # Catch-all for any other requests-related errors
        print(f"❌ Error making request: {e}")
        return None


def get_weather(latitude, longitude):
    """
    Fetch current weather data for given coordinates.

    This function demonstrates how to work with more complex API parameters
    and parse nested JSON responses.

    Args:
        latitude (float): Latitude coordinate
        longitude (float): Longitude coordinate

    Returns:
        dict: Weather data or None if request fails
    """
    # Step 1: Define the weather API endpoint
    weather_url = "https://api.open-meteo.com/v1/forecast"

    # Step 2: Build comprehensive parameters
    # This API lets us specify exactly which weather variables we want
    params = {
        'latitude': latitude,
        'longitude': longitude,
        'current': 'temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code',
        # current= tells the API which current weather variables to include
        # temperature_2m = temperature at 2 meters above ground
        # relative_humidity_2m = humidity percentage
        # wind_speed_10m = wind speed at 10 meters
        # weather_code = numeric code representing conditions (clear, rain, etc.)
        'timezone': 'auto',  # Automatically detect timezone
        'temperature_unit': 'celsius',
        'wind_speed_unit': 'kmh'
    }

    print(f"🌤️  Fetching weather data...")

    try:
        # Step 3: Make the API request
        response = requests.get(weather_url, params=params, timeout=10)

        # Step 4: Check for HTTP errors
        response.raise_for_status()

        # Step 5: Parse the JSON response
        data = response.json()

        # Step 6: Extract current weather from the nested JSON structure
        # The API returns data in a nested format like:
        # { "current": { "temperature_2m": 25.5, ... }, "current_units": { ... } }
        if 'current' in data:
            current = data['current']
            units = data.get('current_units', {})

            # Build a clean weather dictionary
            weather_data = {
                'temperature': current.get('temperature_2m'),
                'temperature_unit': units.get('temperature_2m', '°C'),
                'humidity': current.get('relative_humidity_2m'),
                'humidity_unit': units.get('relative_humidity_2m', '%'),
                'wind_speed': current.get('wind_speed_10m'),
                'wind_speed_unit': units.get('wind_speed_10m', 'km/h'),
                'weather_code': current.get('weather_code'),
                'time': current.get('time'),
                'timezone': data.get('timezone', 'UTC')
            }

            print("✅ Weather data received!")
            return weather_data
        else:
            print("❌ Unexpected API response format")
            return None

    except requests.exceptions.Timeout:
        print("⏱️  Error: Weather request timed out.")
        return None

    except requests.exceptions.ConnectionError:
        print("🌐 Error: Cannot reach weather service. Check internet connection.")
        return None

    except requests.exceptions.HTTPError as e:
        print(f"🚫 HTTP Error: {e}")
        return None

    except requests.exceptions.RequestException as e:
        print(f"❌ Request error: {e}")
        return None

    except json.JSONDecodeError:
        # This happens if the response isn't valid JSON
        print("❌ Error: Received invalid JSON from server")
        return None


def get_hourly_forecast(latitude, longitude, days=3):
    """
    Fetch hourly weather forecast including rain probability for multiple days.

    This function demonstrates:
    - Requesting multiple hourly variables from an API
    - Working with time-series data (arrays of values over time)
    - Organizing data by day (today, tomorrow, day after)

    Args:
        latitude (float): Latitude coordinate
        longitude (float): Longitude coordinate
        days (int): Number of days to forecast (default 3)

    Returns:
        dict: Hourly forecast data organized by day, or None if request fails
    """
    # Step 1: Define the API endpoint (same as before)
    weather_url = "https://api.open-meteo.com/v1/forecast"

    # Step 2: Build parameters for HOURLY forecast data
    # Notice we use 'hourly' instead of 'current' to get time-series data
    params = {
        'latitude': latitude,
        'longitude': longitude,
        'hourly': 'temperature_2m,precipitation_probability,precipitation,weather_code,wind_speed_10m',
        # hourly= requests hour-by-hour data for the next several days
        # precipitation_probability = chance of rain as a percentage (0-100%)
        # precipitation = actual rainfall amount in mm
        # weather_code = condition code for each hour
        # wind_speed_10m = wind speed at 10 meters above ground (km/h)
        'timezone': 'auto',  # Use local timezone
        'forecast_days': days,  # Get forecast for specified number of days
        'temperature_unit': 'celsius',
        'wind_speed_unit': 'kmh'
    }

    print(f"☔ Fetching {days}-day hourly forecast...")

    try:
        # Step 3: Make the API request
        response = requests.get(weather_url, params=params, timeout=10)

        # Step 4: Check for HTTP errors
        response.raise_for_status()

        # Step 5: Parse the JSON response
        data = response.json()

        # Step 6: Extract hourly data
        # The API returns arrays - one value for each hour
        # Example: "time": ["2026-02-22T00:00", "2026-02-22T01:00", ...]
        #          "precipitation_probability": [10, 15, 20, ...]
        if 'hourly' in data:
            hourly = data['hourly']

            # Get the arrays of hourly data
            times = hourly.get('time', [])
            temps = hourly.get('temperature_2m', [])
            rain_prob = hourly.get('precipitation_probability', [])
            precip_amount = hourly.get('precipitation', [])
            weather_codes = hourly.get('weather_code', [])
            wind_speeds = hourly.get('wind_speed_10m', [])

            # Step 7: Combine parallel arrays and organize by day
            # This makes it easier to work with - each hour has all its data together

            # Calculate dates for the next 3 days
            today = date.today()
            tomorrow = today + timedelta(days=1)
            day_after = today + timedelta(days=2)

            # Create separate lists for each day
            forecast_by_day = {
                'today': [],
                'tomorrow': [],
                'day_after': []
            }

            # Date strings for comparison
            today_str = today.isoformat()
            tomorrow_str = tomorrow.isoformat()
            day_after_str = day_after.isoformat()

            # zip() combines multiple lists element-by-element
            # Example: zip([1,2], ['a','b']) → [(1,'a'), (2,'b')]
            for time, temp, prob, amount, code, wind in zip(times, temps, rain_prob, precip_amount, weather_codes, wind_speeds):
                # Create hour data dictionary
                hour_data = {
                    'time': time,
                    'hour': datetime.fromisoformat(time).strftime('%H:%M'),  # Format as HH:MM
                    'temperature': temp,
                    'rain_probability': prob if prob is not None else 0,
                    'precipitation_mm': amount if amount is not None else 0,
                    'weather_code': code,
                    'condition': interpret_weather_code(code),
                    'wind_speed': wind if wind is not None else 0
                }

                # Sort into the appropriate day
                if time.startswith(today_str):
                    forecast_by_day['today'].append(hour_data)
                elif time.startswith(tomorrow_str):
                    forecast_by_day['tomorrow'].append(hour_data)
                elif time.startswith(day_after_str):
                    forecast_by_day['day_after'].append(hour_data)

            total_hours = len(forecast_by_day['today']) + len(forecast_by_day['tomorrow']) + len(forecast_by_day['day_after'])
            print(f"✅ {days}-day forecast received ({total_hours} hours total)!")

            return {
                'forecast_by_day': forecast_by_day,
                'today_date': today_str,
                'tomorrow_date': tomorrow_str,
                'day_after_date': day_after_str,
                'timezone': data.get('timezone', 'UTC')
            }
        else:
            print("❌ Unexpected API response format for hourly data")
            return None

    except requests.exceptions.Timeout:
        print("⏱️  Error: Hourly forecast request timed out.")
        return None

    except requests.exceptions.ConnectionError:
        print("🌐 Error: Cannot reach weather service. Check internet connection.")
        return None

    except requests.exceptions.HTTPError as e:
        print(f"🚫 HTTP Error: {e}")
        return None

    except requests.exceptions.RequestException as e:
        print(f"❌ Request error: {e}")
        return None

    except json.JSONDecodeError:
        print("❌ Error: Received invalid JSON from server")
        return None


def interpret_weather_code(code):
    """
    Convert numeric weather code to human-readable condition.

    Open-Meteo uses WMO weather codes:
    https://open-meteo.com/en/docs
    """
    weather_codes = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Foggy",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        77: "Snow grains",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail"
    }

    return weather_codes.get(code, f"Unknown (code {code})")


def display_weather(city_name, weather_data):
    """
    Display weather data in a nice, formatted way.
    """
    print("\n" + "="*50)
    print(f"🌍 WEATHER REPORT FOR {city_name.upper()}")
    print("="*50)
    print(f"📅 Time: {weather_data['time']}")
    print(f"🌡️  Temperature: {weather_data['temperature']}{weather_data['temperature_unit']}")
    print(f"💧 Humidity: {weather_data['humidity']}{weather_data['humidity_unit']}")
    print(f"💨 Wind Speed: {weather_data['wind_speed']} {weather_data['wind_speed_unit']}")
    print(f"☁️  Conditions: {interpret_weather_code(weather_data['weather_code'])}")
    print(f"🕐 Timezone: {weather_data['timezone']}")
    print("="*50 + "\n")


def display_hourly_rain_forecast(hourly_data, date_label="Today"):
    """
    Display hourly rain forecast in a visual, easy-to-read format.

    This function demonstrates:
    - Iterating through lists of data
    - Formatting data for visual display
    - Creating simple ASCII visualizations

    Args:
        hourly_data (dict): Hourly forecast data
        date_label (str): Label for which day is being displayed (default "Today")
    """
    if not hourly_data or 'forecast' not in hourly_data:
        print("❌ No hourly forecast data available")
        return

    forecast = hourly_data['forecast']

    print("\n" + "="*70)
    print(f"☔ HOURLY RAIN FORECAST FOR {date_label.upper()}")
    print("="*70)
    print(f"🕐 Timezone: {hourly_data.get('timezone', 'UTC')}")
    print("-"*70)

    # Header row
    print(f"{'Time':<8} {'Temp':<8} {'Rain %':<10} {'Amount':<12} {'Condition':<20}")
    print("-"*70)

    # Step 1: Loop through each hour's forecast
    for hour_data in forecast:
        time = hour_data['hour']
        temp = hour_data['temperature']
        rain_prob = hour_data['rain_probability']
        precip = hour_data['precipitation_mm']
        condition = hour_data['condition']

        # Step 2: Create a visual bar for rain probability
        # This shows a simple bar chart using characters
        bar_length = int(rain_prob / 5)  # Each character represents 5%
        rain_bar = '█' * bar_length  # Filled block character

        # Step 3: Color-code the rain probability text (conceptually)
        # High probability = important to show
        if rain_prob >= 70:
            rain_display = f"{rain_prob:>3}% {rain_bar} ⚠️"
        elif rain_prob >= 40:
            rain_display = f"{rain_prob:>3}% {rain_bar} 🌧️"
        elif rain_prob > 0:
            rain_display = f"{rain_prob:>3}% {rain_bar}"
        else:
            rain_display = f"{rain_prob:>3}%"

        # Step 4: Format precipitation amount
        if precip > 0:
            precip_display = f"{precip:.1f} mm"
        else:
            precip_display = "None"

        # Step 5: Truncate condition if too long
        if len(condition) > 18:
            condition = condition[:15] + "..."

        # Step 6: Print the formatted row
        print(f"{time:<8} {temp:>4}°C  {rain_display:<25} {precip_display:<12} {condition:<20}")

    print("="*70)

    # Step 7: Provide a helpful summary
    max_rain_prob = max([h['rain_probability'] for h in forecast])
    total_precip = sum([h['precipitation_mm'] for h in forecast])

    print(f"\n📊 Summary:")
    print(f"   • Highest rain chance: {max_rain_prob}%")
    print(f"   • Total expected rainfall: {total_precip:.1f} mm")

    if max_rain_prob >= 70:
        print(f"   • 🌂 Recommendation: Definitely bring an umbrella!")
    elif max_rain_prob >= 40:
        print(f"   • 🌂 Recommendation: Consider bringing an umbrella")
    else:
        print(f"   • ☀️  Recommendation: Umbrella probably not needed")

    print()


def find_best_running_times(hourly_data):
    """
    Analyze hourly forecast to find the best times to go for a run.

    This function demonstrates:
    - Filtering data based on multiple criteria
    - Scoring algorithm design
    - Conditional logic for decision making
    - Sorting data by custom scores

    Ideal running conditions:
    - Time window: 5 AM - 7 PM (19:00)
    - Temperature: 12-18°C (perfect range)
    - Rain probability: 0-35% (low chance)
    - Wind speed: 0-16 km/h (calm to light breeze)

    Args:
        hourly_data (dict): Hourly forecast data

    Returns:
        list: Sorted list of running-suitable hours with scores
    """
    if not hourly_data or 'forecast' not in hourly_data:
        print("❌ No hourly forecast data available")
        return []

    forecast = hourly_data['forecast']

    # Step 1: Define acceptable running time window
    # Only consider hours between 5 AM and 7 PM (19:00)
    MIN_HOUR = 5   # 5 AM
    MAX_HOUR = 19  # 7 PM (19:00 in 24-hour format)

    # Step 2: Score each hour based on running conditions
    # Higher score = better running conditions
    scored_hours = []

    for hour_data in forecast:
        # Step 3: Filter by time window
        # Extract hour number from time string (e.g., "14:30" -> 14)
        hour_str = hour_data['hour']
        hour_number = int(hour_str.split(':')[0])

        # Skip hours outside the acceptable running window
        if hour_number < MIN_HOUR or hour_number >= MAX_HOUR:
            continue  # Skip to next hour without scoring this one

        temp = hour_data['temperature']
        rain_prob = hour_data['rain_probability']
        wind = hour_data['wind_speed']

        # Step 4: Initialize score (0-100 scale)
        score = 0
        reasons = []  # Track why this hour is good/bad

        # Step 5: Temperature scoring (max 40 points)
        # Perfect range: 12-18°C = full points
        if 12 <= temp <= 18:
            score += 40
            reasons.append("Perfect temp")
        elif 10 <= temp < 12 or 18 < temp <= 20:
            # Close to perfect = good points
            score += 30
            reasons.append("Good temp")
        elif 8 <= temp < 10 or 20 < temp <= 22:
            # Acceptable but not ideal
            score += 20
            reasons.append("OK temp")
        elif 22 < temp <= 25:
            score += 10
            reasons.append("Bit warm")
        else:
            # Too hot or too cold
            reasons.append("⚠️ Too hot/cold")

        # Step 6: Rain probability scoring (max 40 points)
        # 0-35% = safe, higher = worse
        if rain_prob <= 10:
            score += 40
            reasons.append("No rain")
        elif rain_prob <= 20:
            score += 35
            reasons.append("Minimal rain")
        elif rain_prob <= 35:
            score += 30
            reasons.append("Low rain")
        elif rain_prob <= 50:
            score += 15
            reasons.append("⚠️ Some rain")
        else:
            # Above 50% = not good for running
            reasons.append("⚠️ High rain risk")

        # Step 7: Wind speed scoring (max 20 points)
        # 0-16 km/h = ideal
        if wind <= 8:
            score += 20
            reasons.append("Calm wind")
        elif wind <= 16:
            score += 15
            reasons.append("Light breeze")
        elif wind <= 24:
            score += 10
            reasons.append("⚠️ Breezy")
        else:
            # Too windy
            reasons.append("⚠️ Windy")

        # Step 8: Add this hour to the list with its score
        scored_hours.append({
            'hour': hour_data['hour'],
            'time': hour_data['time'],
            'score': score,
            'temperature': temp,
            'rain_probability': rain_prob,
            'wind_speed': wind,
            'condition': hour_data['condition'],
            'reasons': reasons
        })

    # Step 9: Sort by score (highest first)
    # This uses a lambda function as the sorting key
    scored_hours.sort(key=lambda x: x['score'], reverse=True)

    return scored_hours


def display_best_running_times(hourly_data, date_label="Today"):
    """
    Display the best times to go for a run based on weather conditions.

    Shows top 5 best hours and highlights if conditions are generally poor.

    Args:
        hourly_data (dict): Hourly forecast data
        date_label (str): Label for which day is being displayed (default "Today")
    """
    if not hourly_data or 'forecast' not in hourly_data:
        print("❌ No hourly forecast data available")
        return

    # Get scored hours
    scored_hours = find_best_running_times(hourly_data)

    if not scored_hours:
        print("\n" + "="*80)
        print(f"🏃 BEST TIMES TO GO FOR A RUN - {date_label.upper()}")
        print("="*80)
        print("❌ No suitable running times found between 5 AM and 7 PM")
        print("   Try adjusting your time window or check another day's forecast!")
        print("="*80 + "\n")
        return

    print("\n" + "="*80)
    print(f"🏃 BEST TIMES TO GO FOR A RUN - {date_label.upper()}")
    print("="*80)
    print("Time window: 5 AM - 7 PM | Ideal: 12-18°C, <35% rain, <16 km/h wind")
    print("-"*80)

    # Header
    print(f"{'Rank':<6} {'Time':<8} {'Score':<8} {'Temp':<8} {'Rain':<8} {'Wind':<10} {'Assessment':<20}")
    print("-"*80)

    # Step 1: Display top 5 running times
    top_hours = scored_hours[:5]

    for rank, hour_data in enumerate(top_hours, 1):
        time = hour_data['hour']
        score = hour_data['score']
        temp = hour_data['temperature']
        rain = hour_data['rain_probability']
        wind = hour_data['wind_speed']

        # Step 2: Create visual score indicator
        # Score ranges: 80-100 = Excellent, 60-79 = Good, 40-59 = OK, <40 = Poor
        if score >= 80:
            score_display = f"{score}/100 ⭐⭐⭐"
            assessment = "Excellent!"
        elif score >= 60:
            score_display = f"{score}/100 ⭐⭐"
            assessment = "Good"
        elif score >= 40:
            score_display = f"{score}/100 ⭐"
            assessment = "OK"
        else:
            score_display = f"{score}/100"
            assessment = "Not ideal"

        # Step 3: Add emoji based on rank
        rank_emoji = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"#{rank}"

        # Step 4: Print the row
        print(f"{rank_emoji:<6} {time:<8} {score_display:<15} {temp:>4}°C  {rain:>3}%   {wind:>4} km/h  {assessment:<20}")

    print("="*80)

    # Step 5: Provide overall recommendation
    best_score = scored_hours[0]['score']
    best_time = scored_hours[0]['hour']
    best_reasons = scored_hours[0]['reasons']

    print(f"\n🎯 Recommendation:")

    if best_score >= 80:
        print(f"   • ⭐ Excellent running conditions at {best_time}!")
        print(f"   • Why: {', '.join(best_reasons)}")
        print(f"   • 🏃 Perfect day for a run!")
    elif best_score >= 60:
        print(f"   • ✅ Good conditions at {best_time}")
        print(f"   • Why: {', '.join(best_reasons)}")
        print(f"   • 🏃 Should be a nice run")
    elif best_score >= 40:
        print(f"   • ⚠️  Acceptable conditions at {best_time}")
        print(f"   • Why: {', '.join(best_reasons)}")
        print(f"   • 🏃 Doable, but not perfect")
    else:
        print(f"   • ❌ Poor running conditions today")
        print(f"   • Best time is {best_time}, but: {', '.join(best_reasons)}")
        print(f"   • 🏃 Consider indoor workout or delay to another day")

    # Step 6: Show conditions breakdown for best time
    best_hour = scored_hours[0]
    print(f"\n📊 Details for best time ({best_time}):")
    print(f"   • Temperature: {best_hour['temperature']}°C")
    print(f"   • Rain chance: {best_hour['rain_probability']}%")
    print(f"   • Wind speed: {best_hour['wind_speed']} km/h")
    print(f"   • Conditions: {best_hour['condition']}")

    print()


def show_menu():
    """
    Display an interactive menu for choosing which day's forecast to view.

    This function demonstrates:
    - User input handling
    - Input validation
    - Menu-driven interfaces
    - Loop until valid input

    Returns:
        str: User's choice ('today', 'tomorrow', 'day_after', 'new_city', or 'quit')
    """
    while True:
        print("\n" + "="*50)
        print("📅 WHICH DAY'S WEATHER DO YOU WANT TO SEE?")
        print("="*50)
        print("1. Today's weather")
        print("2. Tomorrow's weather")
        print("3. Day after tomorrow")
        print("4. Choose another city")
        print("5. Quit")
        print("-"*50)

        # Get user input
        choice = input("Enter your choice (1-5): ").strip()

        # Validate and return appropriate value
        if choice == '1':
            return 'today'
        elif choice == '2':
            return 'tomorrow'
        elif choice == '3':
            return 'day_after'
        elif choice == '4':
            return 'new_city'
        elif choice == '5':
            return 'quit'
        else:
            # Invalid input - show error and loop again
            print("❌ Invalid choice! Please enter 1, 2, 3, 4, or 5.")


def get_day_data(hourly_data, day_choice):
    """
    Extract forecast data for a specific day from the multi-day forecast.

    Args:
        hourly_data (dict): The full multi-day forecast data
        day_choice (str): Which day to extract ('today', 'tomorrow', 'day_after')

    Returns:
        dict: Forecast data formatted for display functions (compatible with old format)
    """
    if not hourly_data or 'forecast_by_day' not in hourly_data:
        return None

    forecast_by_day = hourly_data['forecast_by_day']

    # Extract the specific day's forecast
    day_forecast = forecast_by_day.get(day_choice, [])

    # Return in the format expected by display functions
    return {
        'forecast': day_forecast,
        'timezone': hourly_data.get('timezone', 'UTC')
    }


def get_date_label(hourly_data, day_choice):
    """
    Get a human-readable date label for the chosen day.

    Args:
        hourly_data (dict): The full multi-day forecast data
        day_choice (str): Which day ('today', 'tomorrow', 'day_after')

    Returns:
        str: Formatted date string
    """
    if day_choice == 'today':
        date_str = hourly_data.get('today_date', '')
        return f"Today ({date_str})"
    elif day_choice == 'tomorrow':
        date_str = hourly_data.get('tomorrow_date', '')
        return f"Tomorrow ({date_str})"
    elif day_choice == 'day_after':
        date_str = hourly_data.get('day_after_date', '')
        return f"Day After Tomorrow ({date_str})"
    return ""


def save_to_json(city_name, weather_data, hourly_data=None, filename='weather_report.json'):
    """
    Save weather data to a JSON file.

    This demonstrates how to:
    - Create a structured data object
    - Serialize Python objects to JSON
    - Write to a file with proper formatting
    """
    # Create a comprehensive report object
    report = {
        'city': city_name,
        'timestamp': datetime.now().isoformat(),  # Current date/time
        'current_weather': weather_data
    }

    # Add hourly forecast if available
    if hourly_data:
        report['hourly_forecast'] = hourly_data

    try:
        # Open file in write mode ('w')
        with open(filename, 'w', encoding='utf-8') as f:
            # json.dump() writes Python object as JSON to file
            # indent=2 makes it human-readable with nice formatting
            # ensure_ascii=False allows unicode characters
            json.dump(report, f, indent=2, ensure_ascii=False)

        print(f"💾 Weather report saved to '{filename}'")
        return True

    except IOError as e:
        print(f"❌ Error saving file: {e}")
        return False


def main():
    """
    Main program flow with interactive menu for multi-day forecasts.

    This demonstrates:
    - Nested loops (outer for cities, inner for days)
    - Menu-driven user interfaces
    - Data organization by day
    - Conditional display based on user choice
    """
    print("\n🌤️  WEATHER CHECKER - 3-Day Forecast with Running Analyzer!")
    print("="*60)

    # Outer loop: Allow checking multiple cities
    while True:
        # Step 1: Get city name from user
        city_name = input("\n🏙️  Enter a city name (or 'quit' to exit): ").strip()

        if city_name.lower() == 'quit':
            print("\n👋 Thanks for using Weather Checker! Goodbye!")
            break

        if not city_name:
            print("❌ City name cannot be empty!")
            continue  # Ask for city again

        # Step 2: Convert city to coordinates (First API call)
        coordinates = get_coordinates(city_name)

        if not coordinates:
            print("\n❌ Could not find coordinates. Try a different city.")
            continue  # Ask for city again

        latitude, longitude, display_name = coordinates

        # Step 3: Fetch current weather data (Second API call)
        weather_data = get_weather(latitude, longitude)

        if not weather_data:
            print("\n❌ Could not fetch weather data. Try a different city.")
            continue  # Ask for city again

        # Show current weather once (for reference)
        display_weather(display_name, weather_data)

        # Step 4: Fetch 3-day hourly forecast data (Third API call)
        print("\n📅 Fetching 3-day forecast...")
        hourly_data = get_hourly_forecast(latitude, longitude, days=3)

        if not hourly_data:
            print("⚠️  Could not fetch forecast data. Try a different city.")
            continue  # Ask for city again

        # Step 5: Inner menu loop - let user choose which day to view
        while True:
            choice = show_menu()

            if choice == 'quit':
                print("\n👋 Thanks for using Weather Checker! Goodbye!")
                return  # Exit entire program

            if choice == 'new_city':
                print("\n🔄 Switching to a new city...")
                break  # Break inner loop, go back to city selection

            # Get the specific day's data
            day_data = get_day_data(hourly_data, choice)
            date_label = get_date_label(hourly_data, choice)

            if not day_data or not day_data['forecast']:
                print(f"\n❌ No forecast data available for {date_label}")
                continue

            # Display the chosen day's forecast
            print(f"\n{'='*60}")
            print(f"📍 {display_name.upper()} - {date_label}")
            print(f"{'='*60}")

            # Show hourly rain forecast
            display_hourly_rain_forecast(day_data, date_label)

            # Show best running times
            display_best_running_times(day_data, date_label)

            # Ask if they want to save this day's data
            save_choice = input("\n💾 Save this forecast to JSON? (y/n): ").strip().lower()
            if save_choice == 'y':
                filename = f"weather_{display_name.replace(' ', '_').replace(',', '')}_{choice}.json"
                save_to_json(display_name, weather_data, day_data, filename)
                print(f"✅ Saved to {filename}")


# This block only runs when the script is executed directly
# (not when imported as a module)
if __name__ == "__main__":
    main()
