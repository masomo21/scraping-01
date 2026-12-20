import json


def load_json(filename):
    """
    Load JSON data from a file.

    Args:
        filename (str): The name of the JSON file to load.

    Returns:
        dict: The loaded JSON data.
    """
    with open(filename, "r", encoding="utf-8") as file:
        return json.load(file)


def analyze_daily_weather(day, temp_threshold=30, wind_threshold=15, humidity_threshold=70):
    """
    Analyze weather data for a single day.

    Args:
        day (dict): The weather data for the day.
        temp_threshold (float): The temperature threshold to determine a hot day.
        wind_threshold (float): The wind speed threshold to determine a windy day.
        humidity_threshold (float): The humidity threshold to determine uncomfortable weather.

    Returns:
        dict: A dictionary with analysis results for the day.
    """
    precipitation = day.get("precipitation", 0.0)
    return {
        "date": day["date"],
        "weather_description": day.get("weather_description", ""),
        "max_temperature": day["max_temperature"],
        "min_temperature": day["min_temperature"],
        "wind_speed": day.get("wind_speed", 0.0),
        "humidity": day.get("humidity", 0),
        "precipitation": precipitation,
        "is_hot_day": day["max_temperature"] > temp_threshold,
        "temperature_swing": round(day["max_temperature"] - day["min_temperature"], 1),
        "is_large_swing": (day["max_temperature"] - day["min_temperature"]) > 10,
        "is_windy_day": day.get("wind_speed", 0.0) > wind_threshold,
        "is_uncomfortable_day": day.get("humidity", 0) > humidity_threshold,
        "is_rainy_day": precipitation > 0,
        "rain_severity": classify_rain(precipitation),
    }


def classify_rain(precipitation):
    """
    Classify rainfall severity by the amount of precipitation (mm).

    Returns:
        str: "none", "light", "moderate" or "heavy".
    """
    if precipitation <= 0:
        return "none"
    if precipitation <= 5:
        return "light"
    if precipitation <= 10:
        return "moderate"
    return "heavy"


def generate_daily_report(analysis):
    """
    Generate a detailed report based on the analysis results for a single day.

    Args:
        analysis (dict): The analysis results for the day.

    Returns:
        str: A detailed report as a string.
    """
    lines = [
        f"Date: {analysis['date']}",
        f"Weather: {analysis.get('weather_description', '')}",
    ]

    # Temperature: real max/min when we have them, and the swing on its own line
    swing = analysis.get("temperature_swing")
    if "max_temperature" in analysis:
        line = f"Temperature: Max {analysis['max_temperature']}°C"
        if "min_temperature" in analysis:
            line += f", Min {analysis['min_temperature']}°C"
        lines.append(line)
    elif swing is not None:
        # Only the swing is known (no max/min): say how far Max is above Min
        lines.append(f"Temperature: Max {swing}°C above Min (day-night swing)")
    if swing is not None:
        is_large = analysis.get("is_large_swing", swing > 10)
        verdict = "a significant swing (more than 10°C)" if is_large else "not a significant swing"
        lines.append(f"- Day-night temperature swing: {swing}°C, {verdict}.")

    lines.append("- It was a hot day." if analysis.get("is_hot_day") else "- It was not a hot day.")
    lines.append("- It was a windy day." if analysis.get("is_windy_day") else "- It was not a windy day.")
    if analysis.get("is_uncomfortable_day"):
        lines.append("- The humidity made the day uncomfortable.")
    else:
        lines.append("- The humidity was comfortable.")
    if analysis.get("is_rainy_day"):
        severity = analysis.get("rain_severity")
        lines.append(f"- It was a rainy day ({severity} rain)." if severity else "- It was a rainy day.")
    else:
        lines.append("- There was no precipitation.")
    return "\n".join(lines)



def summarize_weather_analysis(analyses):
    """
    Summarize the weather analysis over multiple days.

    Args:
        analyses (list of dict): A list of daily analysis results.

    Returns:
        str: A summary report as a string.
    """
    if not analyses:
        return "No data to summarize."

    def day_with_max(key):
        """Return (date, value) of the day with the largest value of `key`,
        or (None, None) if no day has that value."""
        days = [a for a in analyses if key in a]
        if not days:
            return None, None
        best = max(days, key=lambda a: a[key])
        return best["date"], best[key]

    def line(label, key, template):
        date, value = day_with_max(key)
        if date is None:
            return f"{label}: no data"
        return f"{label}: {date} " + template.format(value)

    hot_count = sum(1 for a in analyses if a.get("is_hot_day"))
    windy_count = sum(1 for a in analyses if a.get("is_windy_day"))
    rainy_count = sum(1 for a in analyses if a.get("is_rainy_day"))

    return "\n".join([
        f"Weather Summary ({len(analyses)} days):",
        line("Hottest day", "max_temperature", "with a maximum temperature of {}°C"),
        line("Windiest day", "wind_speed", "with wind speeds of {} km/h"),
        line("Most humid day", "humidity", "with a humidity level of {}%"),
        line("Rainiest day", "precipitation", "with {} mm of precipitation"),
        f"Hot days: {hot_count}, windy days: {windy_count}, rainy days: {rainy_count}",
    ])

if __name__ == "__main__":
    # Load the JSON data
    weather_data = load_json("tokyo_weather_complex.json")

    # Analyze the weather data for each day
    analyses = [analyze_daily_weather(day) for day in weather_data['daily']]

    # Generate and print daily reports
    for analysis in analyses:
        report = generate_daily_report(analysis)
        print(report)
        print()

    # Generate and print a summary report
    summary_report = summarize_weather_analysis(analyses)
    print(summary_report)
