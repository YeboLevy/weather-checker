# 📅 3-Day Forecast Menu System - Complete Guide

## 🎯 What's New

Your weather checker now has an **interactive menu system** that lets you:
1. ✅ Fetch weather for the next **3 days** in one API call
2. ✅ Choose which day you want to view (Today, Tomorrow, Day After)
3. ✅ See hourly forecasts and running recommendations for any day
4. ✅ Check multiple days without restarting the program
5. ✅ Save specific days to separate JSON files

---

## 🎮 How to Use It

### Step-by-Step:

1. **Enter a city name** (e.g., "Johannesburg")
2. **See current weather** (shown automatically)
3. **Choose from menu:**
   - `1` - See today's forecast
   - `2` - See tomorrow's forecast
   - `3` - See day after tomorrow
   - `4` - Quit

4. **View the forecast** for that day
5. **Optionally save** to JSON
6. **Menu repeats** - choose another day or quit!

---

## 🔍 Example Session

```
🏙️  Enter a city name: Johannesburg

[Current weather shown]

📅 WHICH DAY'S WEATHER DO YOU WANT TO SEE?
1. Today's weather
2. Tomorrow's weather
3. Day after tomorrow
4. Quit

Enter your choice (1-4): 2

[Shows tomorrow's forecast]

💾 Save this forecast to JSON? (y/n): y
✅ Saved to weather_tomorrow.json

📅 WHICH DAY'S WEATHER DO YOU WANT TO SEE?
[Menu appears again - check another day or quit]
```

---

## 🎓 New Python Concepts You Learned

### 1. **While Loops for Menus**

Create repeating menus that loop until user quits:

```python
while True:
    choice = show_menu()

    if choice == 'quit':
        break  # Exit the loop

    # Process the choice
    process_choice(choice)

# Loop continues until 'break' is called
```

**How it works:**
- `while True:` - Loop forever (until broken)
- User makes a choice
- If choice is 'quit', `break` exits the loop
- Otherwise, process the choice and loop again

### 2. **Input Validation Loop**

Keep asking until valid input is received:

```python
while True:
    choice = input("Enter 1-4: ").strip()

    if choice in ['1', '2', '3', '4']:
        return choice  # Valid input - exit loop
    else:
        print("❌ Invalid! Try again.")
        # Loop continues for invalid input
```

**Pattern:**
- Loop forever
- Get input
- Check if valid
- Return if valid, loop again if not

### 3. **Dictionary with Lists**

Organize data hierarchically:

```python
forecast_by_day = {
    'today': [hour1, hour2, hour3, ...],      # List of hours
    'tomorrow': [hour1, hour2, hour3, ...],   # Another list
    'day_after': [hour1, hour2, hour3, ...]   # Another list
}

# Access a specific day
today_forecast = forecast_by_day['today']
```

### 4. **Timedelta for Date Math**

Add/subtract days from dates:

```python
from datetime import date, timedelta

today = date.today()           # 2026-02-22
tomorrow = today + timedelta(days=1)   # 2026-02-23
day_after = today + timedelta(days=2)  # 2026-02-24

# Also works:
yesterday = today - timedelta(days=1)  # 2026-02-21
next_week = today + timedelta(days=7)  # 2026-03-01
```

### 5. **Default Parameter Values**

Functions with optional parameters:

```python
def display_forecast(data, date_label="Today"):
    # If date_label not provided, uses "Today"
    print(f"Forecast for {date_label}")

# Call with default
display_forecast(data)              # Uses "Today"

# Call with custom value
display_forecast(data, "Tomorrow")  # Uses "Tomorrow"
```

### 6. **Input with `.strip()`**

Remove whitespace from user input:

```python
choice = input("Enter choice: ").strip()

# Without strip:
"  1  " == "1"  # False (spaces don't match)

# With strip:
"  1  ".strip() == "1"  # True (spaces removed)
```

### 7. **String Formatting with f-strings**

Dynamic filenames and labels:

```python
day = "tomorrow"
filename = f"weather_{day}.json"  # "weather_tomorrow.json"

date = "2026-02-23"
label = f"Tomorrow ({date})"      # "Tomorrow (2026-02-23)"
```

---

## 🔧 How It Works Behind the Scenes

### Data Flow Diagram:

```
1. User enters city
        ↓
2. Fetch coordinates (API call #1)
        ↓
3. Fetch current weather (API call #2)
        ↓
4. Fetch 3-day forecast (API call #3) ← NEW!
   - Gets 72 hours of data (24 × 3)
        ↓
5. Organize by day:
   - today: hours 0-23
   - tomorrow: hours 24-47
   - day_after: hours 48-71
        ↓
6. Show menu (loop):
   - User picks a day
   - Extract that day's data
   - Display forecast
   - Show running times
   - Ask to save
   - Repeat menu
        ↓
7. User quits → Program ends
```

### Key Functions:

#### `get_hourly_forecast(lat, lon, days=3)`
- Fetches weather for multiple days
- Returns data organized by day

#### `show_menu()`
- Displays menu options
- Validates input
- Returns user's choice

#### `get_day_data(hourly_data, day_choice)`
- Extracts specific day's forecast
- Returns format compatible with display functions

#### `get_date_label(hourly_data, day_choice)`
- Creates readable date labels
- "Today (2026-02-22)", "Tomorrow (2026-02-23)", etc.

---

## 📊 Data Structure

### Before (Single Day):
```python
{
    'forecast': [hour1, hour2, hour3, ...],  # 24 hours
    'timezone': 'Africa/Johannesburg'
}
```

### Now (Multi-Day):
```python
{
    'forecast_by_day': {
        'today': [hour1, hour2, ...],      # 24 hours
        'tomorrow': [hour1, hour2, ...],   # 24 hours
        'day_after': [hour1, hour2, ...]   # 24 hours
    },
    'today_date': '2026-02-22',
    'tomorrow_date': '2026-02-23',
    'day_after_date': '2026-02-24',
    'timezone': 'Africa/Johannesburg'
}
```

---

## 🎯 Understanding the Menu Loop

### Pattern Breakdown:

```python
while True:                        # 1. Loop forever
    choice = show_menu()          # 2. Get user's choice

    if choice == 'quit':          # 3. Check if quitting
        print("Goodbye!")
        break                     # 4. Exit loop

    # Process the choice
    handle_choice(choice)         # 5. Do something with choice

    # Loop automatically repeats  # 6. Back to step 1
```

### Why This Pattern?

**Alternative (BAD):**
```python
# Without loop - program ends after one choice
choice = show_menu()
handle_choice(choice)
# Program exits - can't check another day!
```

**With Loop (GOOD):**
```python
# With loop - can check multiple days
while True:
    choice = show_menu()
    if choice == 'quit':
        break
    handle_choice(choice)
    # Menu reappears - check another day!
```

---

## 💡 Real-World Applications

This menu pattern is used everywhere:

### 1. **ATM Machines**
```
1. Check Balance
2. Withdraw Money
3. Deposit Money
4. Exit

[Menu repeats after each action]
```

### 2. **Restaurant Ordering Systems**
```
1. Add Item
2. Remove Item
3. View Cart
4. Checkout

[Menu repeats until checkout]
```

### 3. **Game Main Menus**
```
1. New Game
2. Load Game
3. Settings
4. Quit

[Menu repeats until quit]
```

### 4. **Admin Dashboards**
```
1. View Users
2. View Reports
3. Settings
4. Logout

[Menu repeats until logout]
```

---

## 🧪 Testing Different Days

### Today's Forecast:
```
Enter choice: 1

Best time: 05:00 (16.5°C, 0% rain)
Conditions: Perfect early morning
```

### Tomorrow's Forecast:
```
Enter choice: 2

Best time: 05:00 (16.3°C, 18% rain)
Conditions: Slightly more rain, still good
```

### Day After Tomorrow:
```
Enter choice: 3

Best time: Varies based on weather
Conditions: Check for changes
```

---

## 🔄 Comparison: Today vs Tomorrow

### Today (2026-02-22):
- 🥇 Best time: 05:00 - **100/100** score
- Temperature: 16.5°C (perfect!)
- Rain: 0% (none!)
- Wind: 5.2 km/h (calm)

### Tomorrow (2026-02-23):
- 🥇 Best time: 05:00 - **90/100** score
- Temperature: 16.3°C (still perfect)
- Rain: 18% (light chance)
- Wind: 11.2 km/h (light breeze)

**Insight:** Today is better for running!

---

## 🎨 Customization Options

### Change Number of Days:

In `main()` function:
```python
# Current: 3 days
hourly_data = get_hourly_forecast(latitude, longitude, days=3)

# Change to 7 days:
hourly_data = get_hourly_forecast(latitude, longitude, days=7)

# Then add more menu options for days 4-7
```

### Change Menu Options:

In `show_menu()` function:
```python
print("1. Today")
print("2. Tomorrow")
print("3. Next 3 days (summary)")  # New option
print("4. Best day this week")      # New option
print("5. Quit")
```

### Auto-select Best Day:

Add to main:
```python
def find_best_day(hourly_data):
    """Find which day has the best running conditions"""
    best_scores = {}

    for day in ['today', 'tomorrow', 'day_after']:
        day_data = get_day_data(hourly_data, day)
        scored = find_best_running_times(day_data)
        if scored:
            best_scores[day] = scored[0]['score']

    # Return day with highest score
    return max(best_scores, key=best_scores.get)

# Usage:
best_day = find_best_day(hourly_data)
print(f"🏆 Best day for running: {best_day}")
```

---

## 📁 File Saving

### Different Files for Each Day:

```python
if choice == 'today':
    filename = 'weather_today.json'
elif choice == 'tomorrow':
    filename = 'weather_tomorrow.json'
elif choice == 'day_after':
    filename = 'weather_day_after.json'

save_to_json(city, weather, data, filename)
```

### Result:
- `weather_today.json`
- `weather_tomorrow.json`
- `weather_day_after.json`

All saved separately for comparison!

---

## 🚀 Advanced Features to Add

### 1. **Compare All Days**
```python
def compare_days(hourly_data):
    print("\n3-DAY COMPARISON:")
    for day in ['today', 'tomorrow', 'day_after']:
        day_data = get_day_data(hourly_data, day)
        best = find_best_running_times(day_data)[0]
        print(f"{day}: {best['score']}/100 at {best['hour']}")
```

### 2. **Weekly View**
```python
# Fetch 7 days
hourly_data = get_hourly_forecast(lat, lon, days=7)

# Show summary for whole week
for i in range(7):
    day = date.today() + timedelta(days=i)
    print(f"{day}: Best time...")
```

### 3. **Smart Recommendations**
```python
# Analyze all 3 days, recommend the best one
def recommend_best_day():
    scores = analyze_all_days()
    best_day = max(scores)
    print(f"💡 Recommend running on {best_day}")
```

---

## ✅ What You've Mastered

✅ **Interactive Menus** - Loop-based user interfaces
✅ **While Loops** - Repeating until condition met
✅ **Input Validation** - Ensure valid user input
✅ **Break Statement** - Exit loops early
✅ **Dictionary Organization** - Group data by category
✅ **Date Arithmetic** - Add/subtract days with timedelta
✅ **Default Parameters** - Optional function arguments
✅ **Data Extraction** - Pull specific subsets from larger datasets
✅ **User Flow Design** - Multi-step interactive programs

---

## 🎯 The Power of Menus

You've learned how to build **interactive applications** that:
- Don't just run once and exit
- Let users explore data their way
- Provide multiple options
- Loop until user is done

This is how real applications work! 🌟

**Next level:** Add even more menu options, like:
- "Show me the best day this week"
- "Alert me if rain > 50% any day"
- "Compare weather between two cities"

Your weather checker is now a full-fledged interactive app! 🎉
