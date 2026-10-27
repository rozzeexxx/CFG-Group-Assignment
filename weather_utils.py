import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("API_KEY")


# The following function helps to retrieve data from the OpenWeatherMap API. 
# As the API doesn't support city names directly anymore, I had to use the Geocoding API first to 
# get the longitude and latitude data for the city.
def getting_coordinates(city_name):

    location_url = f"http://api.openweathermap.org/geo/1.0/direct?q={city_name}&limit={1}&appid={api_key}"

    try:
        location_response = requests.get(location_url)
        data = location_response.json()

        latitude = data[0].get("lat")  
        longitude = data[0].get("lon") 

        return latitude, longitude

    # Handles request error, response which doesn't contain the expected key, the weather list is empty
    # or the response contains invalid JSON.
    except (requests.RequestException, KeyError, IndexError, ValueError):
        return {"error": "Unable to retrieve location coordinates."}, 502


# Using these pieces of data, I could get the temperature of the choosen cities.
def getting_weather(latitude, longitude):

    weather_url = f"https://api.openweathermap.org/data/2.5/weather?lat={latitude}&lon={longitude}&appid={api_key}"

    try:
        weather_response = requests.get(weather_url)
        weather_data = weather_response.json()
        condition = weather_data["weather"][0]["main"]

        return {"condition": condition}

    except (requests.RequestException, KeyError, IndexError, ValueError):
        return {"error": "Unable to retrieve weather data."}, 502

     
# Determining the mood of the pet by the weather condition.
def pet_mood(condition):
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
        return "The condition is not known." # This line disappeared from the previous commit.