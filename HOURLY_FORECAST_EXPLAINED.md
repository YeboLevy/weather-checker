# 🌧️ Hourly Rain Forecast - What We Added

## 🎯 New Features

You asked for hourly rain chances, and now the weather checker shows:
- ☔ Hour-by-hour rain probability (0-100%)
- 🌧️ Expected precipitation amount in millimeters
- 🌡️ Temperature for each hour
- ☁️ Weather conditions for each hour
- 📊 Visual bar chart showing rain likelihood
- 💡 Smart recommendations (bring umbrella or not)

---

## 📚 New API Concepts You Learned

### 1. **Working with Time-Series Data**

**Before:** We requested a single point in time (current weather)
```python
'current': 'temperature_2m,humidity'
```

**Now:** We request arrays of data over time (hourly forecast)
```python
'hourly': 'temperature_2m,precipitation_probability'
'forecast_days': 1  # Get 24 hours of data
```

### 2. **API Response - Arrays Instead of Single Values**

**Current Weather Response:**
```json
{
  "current": {
    "temperature_2m": 24.0
  }
}
```

**Hourly Forecast Response:**
```json
{
  "hourly": {
    "time": ["2026-02-22T00:00", "2026-02-22T01:00", ...],
    "temperature_2m": [16.8, 16.5, 16.1, ...],
    "precipitation_probability": [5, 15, 40, ...]
  }
}
```

### 3. **Processing Parallel Arrays with `zip()`**

The API returns data as parallel arrays (all temperatures in one array, all times in another). We combine them:

```python
times = ["00:00", "01:00", "02:00"]
temps = [16.8, 16.5, 16.1]
rain_prob = [5, 15, 40]

# zip() combines them element-by-element
for time, temp, prob in zip(times, temps, rain_prob):
    print(f"{time}: {temp}°C, {prob}% rain")

# Output:
# 00:00: 16.8°C, 5% rain
# 01:00: 16.5°C, 15% rain
# 02:00: 16.1°C, 40% rain
```

### 4. **Filtering Data**

We only want today's hours, so we filter:
```python
today = date.today().isoformat()  # "2026-02-22"

for time in times:
    if time.startswith(today):  # Only include today's data
        # Process this hour
```

### 5. **List Comprehensions for Analysis**

Calculate max and sum across all hours:
```python
# Find highest rain probability
max_rain = max([h['rain_probability'] for h in forecast])

# Calculate total rainfall
total = sum([h['precipitation_mm'] for h in forecast])
```

---

## 🔍 Code Breakdown

### New Function: `get_hourly_forecast()`

**Purpose:** Fetch hour-by-hour weather data

**Key Parameters:**
```python
params = {
    'hourly': 'temperature_2m,precipitation_probability,precipitation,weather_code',
    'forecast_days': 1  # Only today (24 hours)
}
```

**What It Returns:**
```python
{
    'forecast': [
        {
            'time': '2026-02-22T00:00',
            'hour': '00:00',
            'temperature': 16.8,
            'rain_probability': 5,
            'precipitation_mm': 0.0,
            'weather_code': 1,
            'condition': 'Mainly clear'
        },
        # ... 23 more hours
    ],
    'timezone': 'Africa/Johannesburg'
}
```

### New Function: `display_hourly_rain_forecast()`

**Purpose:** Show the data in a nice visual format

**Visual Elements:**
1. **Bar Chart:** Uses `█` characters to show rain probability
   - Each `█` = 5% rain chance
   - `60%` = `████████████` (12 blocks)

2. **Color Coding (conceptual):**
   - 0-39%: Normal display
   - 40-69%: Add 🌧️ emoji
   - 70%+: Add ⚠️ emoji (high chance)

3. **Summary Statistics:**
   - Maximum rain probability
   - Total expected rainfall
   - Umbrella recommendation

---

## 📊 Understanding the Output

### Example Hour:
```
18:00    22.0°C  60% ████████████ 🌧️      0.3 mm       Slight rain sho...
```

**Reading it:**
- `18:00` - 6 PM local time
- `22.0°C` - Temperature at that hour
- `60%` - 60% chance of rain
- `████████████` - Visual representation (12 blocks = 60%)
- `🌧️` - Warning emoji (40%+ rain chance)
- `0.3 mm` - Expected rainfall amount
- `Slight rain sho...` - Weather condition (truncated)

### Summary Section:
```
📊 Summary:
   • Highest rain chance: 60%
   • Total expected rainfall: 1.0 mm
   • 🌂 Recommendation: Consider bringing an umbrella
```

**Logic:**
- If max ≥ 70%: "Definitely bring an umbrella!"
- If max ≥ 40%: "Consider bringing an umbrella"
- If max < 40%: "Umbrella probably not needed"

---

## 🎓 Advanced Python Concepts Used

### 1. **List Comprehension**
```python
# Extract all rain probabilities from the forecast
rain_probs = [h['rain_probability'] for h in forecast]

# Traditional way (longer):
rain_probs = []
for h in forecast:
    rain_probs.append(h['rain_probability'])
```

### 2. **Built-in Functions: `max()` and `sum()`**
```python
max_rain = max([5, 15, 40, 60])  # Returns: 60
total = sum([0.1, 0.2, 0.3])     # Returns: 0.6
```

### 3. **String Formatting with f-strings**
```python
time = "18:00"
temp = 22.0
prob = 60

# Align text with < (left), > (right), ^ (center)
print(f"{time:<8} {temp:>4}°C  {prob:>3}%")
# Output: "18:00    22.0°C   60%"
```

### 4. **Character Repetition for Visualization**
```python
percentage = 60
bar_length = percentage // 5  # Integer division: 60 // 5 = 12
bar = '█' * bar_length         # Repeat character: '█' * 12
# Result: "████████████"
```

### 5. **Conditional Logic for Visual Feedback**
```python
if rain_prob >= 70:
    display = f"{rain_prob}% {bar} ⚠️"
elif rain_prob >= 40:
    display = f"{rain_prob}% {bar} 🌧️"
else:
    display = f"{rain_prob}%"
```

### 6. **Working with Dates and Times**
```python
from datetime import datetime, date

# Get today's date
today = date.today().isoformat()  # "2026-02-22"

# Parse ISO format time string
dt = datetime.fromisoformat("2026-02-22T18:00")

# Format it nicely
time_str = dt.strftime('%H:%M')  # "18:00"
```

---

## 🧪 Data Flow Diagram

```
1. User enters city
        ↓
2. Get coordinates (API call #1)
        ↓
3. Get current weather (API call #2)
        ↓
4. Get hourly forecast (API call #3) ← NEW!
        ↓
5. Process hourly arrays with zip()
        ↓
6. Filter for today only
        ↓
7. Display visual forecast
        ↓
8. Calculate summary statistics
        ↓
9. Save to JSON
```

---

## 🔗 API Parameters Explained

### `forecast_days`
Controls how many days of forecast to retrieve:
- `forecast_days=1` → 24 hours (today only)
- `forecast_days=3` → 72 hours (3 days)
- `forecast_days=7` → 168 hours (full week)

### `precipitation_probability`
- Type: Integer (0-100)
- Meaning: Percentage chance of rain in that hour
- 0% = No rain expected
- 50% = 50/50 chance
- 100% = Rain is certain

### `precipitation`
- Type: Float (millimeters)
- Meaning: Expected rainfall amount
- 0.0 mm = No rain
- 0.1-2.0 mm = Light rain
- 2.0-10.0 mm = Moderate rain
- 10.0+ mm = Heavy rain

---

## 💡 Experiments to Try

### 1. **Extend to Multiple Days**
Change this line:
```python
'forecast_days': 1  # Change to 3 or 7
```
Then update the filter to show tomorrow or next week!

### 2. **Add More Weather Variables**
Try adding to the `hourly` parameter:
- `cloud_cover` - Cloud coverage percentage
- `wind_speed_10m` - Wind speed
- `visibility` - How far you can see
- `uv_index` - UV radiation level

Check [Open-Meteo API docs](https://open-meteo.com/en/docs) for all options!

### 3. **Create Weather Alerts**
```python
# Alert if heavy rain expected
for hour in forecast:
    if hour['rain_probability'] > 80:
        print(f"⚠️ ALERT: {hour['hour']} - {hour['rain_probability']}% rain!")
```

### 4. **Find Best Time for Outdoor Activity**
```python
# Find hours with < 20% rain and temp > 20°C
good_hours = [h for h in forecast
              if h['rain_probability'] < 20 and h['temperature'] > 20]
```

---

## 🎯 What You've Mastered

✅ **API Time-Series Data** - Working with arrays of values over time
✅ **Data Processing** - Using `zip()` to combine parallel arrays
✅ **Data Filtering** - Selecting only relevant data points
✅ **List Comprehensions** - Concise data transformation
✅ **Aggregation Functions** - `max()`, `sum()` for analysis
✅ **Visual Formatting** - Creating ASCII charts
✅ **String Alignment** - Professional-looking tables
✅ **Conditional Logic** - Context-aware display
✅ **Date/Time Handling** - Parsing and formatting timestamps

---

## 📖 Real-World Applications

This pattern of working with time-series data from APIs is used in:
- 📈 **Stock market apps** - Price over time
- 🏃 **Fitness trackers** - Heart rate, steps per hour
- 📊 **Analytics dashboards** - Traffic, sales over time
- 🌡️ **IoT devices** - Sensor readings over time
- 📺 **Streaming services** - Viewing statistics

You're now equipped to work with any API that returns time-series data!

---

## 🚀 Next Challenge Ideas

1. **Compare two cities** - Show which has better weather
2. **Weather history** - Save daily forecasts and compare accuracy
3. **Smart notifications** - Alert if rain > 70% in next 2 hours
4. **Weekly planner** - Best day this week for outdoor activity
5. **Travel advisor** - Compare weather in multiple destinations

Happy coding! ☔🌤️
