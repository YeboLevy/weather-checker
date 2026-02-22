# 🎓 Weather Checker - API Learning Guide

## 🚀 Getting Started

### 1. Install the requests library
```bash
pip install -r requirements.txt
```

### 2. Run the program
```bash
python weather_checker.py
```

### 3. Try it out!
Enter a city name like:
- `Johannesburg`
- `London`
- `Tokyo`
- `New York`

---

## 📚 What You're Learning

### The Requests Library - Core Concepts

#### 1. **Making a GET Request**
```python
response = requests.get(url, params=params, timeout=10)
```
- `url` - The API endpoint you're calling
- `params` - Query parameters (added to URL as `?key=value&key2=value2`)
- `timeout` - How long to wait before giving up (in seconds)

#### 2. **The Response Object**
When you make a request, you get back a Response object with:

| Attribute/Method | What It Does | Example |
|-----------------|--------------|---------|
| `response.status_code` | HTTP status code | `200` (success), `404` (not found), `500` (server error) |
| `response.ok` | True if status < 400 | `True` or `False` |
| `response.json()` | Parse JSON response | Returns Python dict/list |
| `response.text` | Raw text response | String of the response |
| `response.raise_for_status()` | Raise exception if error | Throws HTTPError for 4xx/5xx |

#### 3. **HTTP Status Codes**
- `200` - OK (success!)
- `400` - Bad Request (you sent bad data)
- `404` - Not Found (endpoint doesn't exist)
- `500` - Internal Server Error (server crashed)
- `503` - Service Unavailable (server is down)

---

## 🔍 How The Weather Checker Works

### Flow Diagram:
```
1. User enters city name
         ↓
2. Call Geocoding API → Get coordinates (lat, lon)
         ↓
3. Call Weather API → Get current weather
         ↓
4. Display formatted results
         ↓
5. Save to weather_report.json
```

### API Call #1: Geocoding (City → Coordinates)
**Why?** The weather API needs latitude/longitude, not city names.

**Request:**
```python
GET https://geocoding-api.open-meteo.com/v1/search?name=Johannesburg&count=1
```

**Response Example:**
```json
{
  "results": [
    {
      "name": "Johannesburg",
      "latitude": -26.20227,
      "longitude": 28.04363,
      "country": "South Africa"
    }
  ]
}
```

### API Call #2: Weather (Coordinates → Weather Data)
**Request:**
```python
GET https://api.open-meteo.com/v1/forecast?latitude=-26.20227&longitude=28.04363&current=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code
```

**Response Example:**
```json
{
  "current": {
    "time": "2026-02-22T14:00",
    "temperature_2m": 25.5,
    "relative_humidity_2m": 45,
    "wind_speed_10m": 12.3,
    "weather_code": 1
  },
  "current_units": {
    "temperature_2m": "°C",
    "relative_humidity_2m": "%",
    "wind_speed_10m": "km/h"
  }
}
```

---

## 🛡️ Error Handling - What Can Go Wrong?

### 1. **Network Errors**
**Problem:** No internet connection, server is down
**Exception:** `requests.exceptions.ConnectionError`
**How we handle it:**
```python
except requests.exceptions.ConnectionError:
    print("Cannot reach server. Check internet connection.")
```

### 2. **Timeout Errors**
**Problem:** Server takes too long to respond
**Exception:** `requests.exceptions.Timeout`
**How we handle it:**
```python
except requests.exceptions.Timeout:
    print("Request timed out after 10 seconds")
```

### 3. **HTTP Errors**
**Problem:** Server returns error status (404, 500, etc.)
**Exception:** `requests.exceptions.HTTPError`
**How we handle it:**
```python
response.raise_for_status()  # This raises HTTPError if status >= 400
except requests.exceptions.HTTPError as e:
    print(f"HTTP Error: {e}")
```

### 4. **JSON Parsing Errors**
**Problem:** Response isn't valid JSON
**Exception:** `json.JSONDecodeError`
**How we handle it:**
```python
except json.JSONDecodeError:
    print("Received invalid JSON from server")
```

### 5. **Missing Data**
**Problem:** API response doesn't have expected fields
**How we handle it:**
```python
# Use .get() with default values instead of direct access
country = result.get('country', 'Unknown')  # Returns 'Unknown' if key missing

# Check if key exists
if 'results' in data:
    # Process results
```

---

## 🧪 Experiments To Try

### 1. **Test Error Handling**
- Enter a fake city: `asdfghjkl`
- Turn off WiFi and run the program
- Modify the URL to break it: `https://api.open-meteo.com/v1/WRONG`

### 2. **Modify The Code**
- Add more weather parameters (see [API docs](https://open-meteo.com/en/docs))
- Change temperature to Fahrenheit: `'temperature_unit': 'fahrenheit'`
- Get forecast data instead of current weather
- Add precipitation (rain) data

### 3. **Add Features**
- Ask for multiple cities
- Compare weather between two cities
- Create a weather history by appending to JSON instead of overwriting
- Add a `--city` command line argument

---

## 📖 Key Python Concepts Used

### 1. **Function Decomposition**
We broke the program into small, focused functions:
- `get_coordinates()` - One job: get lat/lon
- `get_weather()` - One job: get weather data
- `display_weather()` - One job: show results
- `save_to_json()` - One job: save to file

### 2. **Try/Except Blocks**
Handle errors gracefully instead of crashing:
```python
try:
    # Code that might fail
    response = requests.get(url)
except SomeError:
    # Handle the error
    print("Something went wrong")
```

### 3. **Dictionary Methods**
- `.get(key, default)` - Safe access with fallback
- `key in dict` - Check if key exists

### 4. **JSON Handling**
- `response.json()` - Parse JSON string → Python dict
- `json.dump(data, file)` - Write Python dict → JSON file

### 5. **String Formatting**
- f-strings: `f"Temperature: {temp}°C"`
- `.strip()` - Remove whitespace
- `.upper()` - Convert to uppercase

---

## 🌐 Understanding the API URLs

### What happens when you call this?
```python
params = {'name': 'London', 'count': 1}
requests.get('https://api.example.com/search', params=params)
```

The actual URL becomes:
```
https://api.example.com/search?name=London&count=1
```

**Query parameters** (after `?`) are key-value pairs:
- Separated by `&`
- Format: `key=value`
- Automatically URL-encoded by requests

---

## 📊 Reading JSON Responses

### Nested JSON Structure:
```json
{
  "current": {
    "temperature_2m": 25.5,
    "humidity": 60
  },
  "units": {
    "temperature_2m": "°C"
  }
}
```

### Accessing nested data in Python:
```python
data = response.json()
temp = data['current']['temperature_2m']  # 25.5
unit = data['units']['temperature_2m']     # "°C"
```

### Safe access with .get():
```python
# If key doesn't exist, returns None instead of raising KeyError
temp = data.get('current', {}).get('temperature_2m')
```

---

## 🎯 Next Steps

1. **Read through the code** - Every line has comments explaining what it does
2. **Run the program** - Try different cities
3. **Break things** - Test error handling by causing errors
4. **Modify it** - Add your own features
5. **Explore the API** - Check [Open-Meteo docs](https://open-meteo.com/en/docs) for more options

---

## 🔗 Useful Resources

- [Requests Library Documentation](https://requests.readthedocs.io/)
- [Open-Meteo API Docs](https://open-meteo.com/en/docs)
- [HTTP Status Codes](https://http.cat/)
- [JSON Tutorial](https://www.json.org/)
- [Python Exception Handling](https://docs.python.org/3/tutorial/errors.html)

---

## ❓ Common Questions

**Q: Do I need an API key?**
A: No! Open-Meteo is completely free with no authentication required.

**Q: What if the API changes?**
A: APIs can change. Always check the documentation. If something breaks, the error handling will catch it.

**Q: Why use requests instead of urllib?**
A: `requests` is much more user-friendly. Compare:
```python
# Using requests (simple!)
response = requests.get(url, params={'name': 'London'})

# Using urllib (complex!)
import urllib.request
import urllib.parse
params = urllib.parse.urlencode({'name': 'London'})
url_with_params = f"{url}?{params}"
response = urllib.request.urlopen(url_with_params)
```

**Q: Can I use this with other APIs?**
A: Absolutely! The patterns here work for most REST APIs. Just change the URL and parameters.

---

Happy coding! 🚀
