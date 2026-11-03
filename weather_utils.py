import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("API_KEY")


# The following function helps to retrieve data from the OpenWeatherMap API. 
# As the API doesn't support city names directly anymore, I had to use the Geocoding API first to 
# get the longitude and latitude data for the city.
def getting_coordinates(city_name):

    location_url = f"https://api.openweathermap.org/geo/1.0/direct?q={city_name}&limit={1}&appid={api_key}"

    try:
        # timeout= The maximum time (in seconds) that the request will wait before raising a requests.exceptions.Timeout error.
        location_response = requests.get(location_url, timeout=10)
        # Checks whether an HTTP request was successful or whether the server returned an HTTP error status code.
        # If the status code is successful, the code continues. If there is an error, Python raises a requests.exceptions.HTTPError.
        location_response.raise_for_status()

        data = location_response.json()

        if not data:
            return {"error": "Location is not found."}

        latitude = data[0].get("lat")  
        longitude = data[0].get("lon") 

        if latitude is None or longitude is None:
            return {"error": "Coordinates are not found."}

        return latitude, longitude

    # Handles request error, response which doesn't contain the expected key, the weather list is empty
    # or the response contains invalid JSON.
    except (requests.RequestException, KeyError, IndexError, ValueError):
        return {"error": "Unable to retrieve location coordinates."}


# Using these pieces of data, I could get the weather condition of the choosen cities.
def getting_weather(latitude, longitude):

    weather_url = f"https://api.openweathermap.org/data/2.5/weather?lat={latitude}&lon={longitude}&appid={api_key}"

    try:
        weather_response = requests.get(weather_url, timeout= 10)
        weather_response.raise_for_status()

        weather_data = weather_response.json()

        condition = weather_data["weather"][0]["main"]

        return {"condition": condition}

    except (requests.RequestException, KeyError, IndexError, ValueError):
        return {"error": "Unable to retrieve weather data."}

     
# Determining the mood of the pet by the weather condition.
def pet_mood(condition):

    condition = condition.strip().title() # Removes unnecessary spaces and standardises capitalisation.

    if condition == "Clear":
        return "Happy."
    elif condition == "Clouds":
        return "Sleepy."
    elif condition == "Rain":
        return "Sad."
    elif condition == "Snow":
        return "Excited!"
    elif condition == "Thunderstorm":
        return "Scared."
    elif condition == "Drizzle":
        return "Tired."
    else:
        return "The condition is not known."