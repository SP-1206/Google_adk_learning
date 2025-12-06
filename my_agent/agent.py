from google.adk.agents.llm_agent import Agent
from typing import Union,Optional
import pytz
import geopy.geocoders
from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder
from datetime import datetime,timedelta
import ssl
import certifi
import os
from dotenv import load_dotenv
import requests
import json
from scipy.constants import convert_temperature


def get_city_name(address:str) -> geopy.location.Location:
    try:
        ctx = ssl.create_default_context(cafile=certifi.where())
        geopy.geocoders.options.default_ssl_context = ctx
        geolocator = Nominatim(user_agent="test",scheme="http")
        location=geolocator.geocode(address)
        return location
    except Exception as e:
        print(e)



def get_current_weather(city:str) -> dict:
    """
    returns the weather conditions for the city specified as an argument
    Args:
        city(str): the name of the city for which we want to get the weather
    Retruns:
        dict status, city, weather, current_temperature, minimum_temperature, maximum_temperature, humidity or error message
    """
    try:
        load_dotenv()
        res=requests.get(f"http://api.openweathermap.org/data/2.5/weather/?appid={os.getenv('WEATHER_COM_API_KEY')}&q={city}").json()
        if res["cod"]!="404":
            weather=res["weather"][0]["description"]
            current_temperature=res["main"]["temp"]
            min_temperature=res["main"]["temp_min"]
            max_temperature=res["main"]["temp_max"]
            current_temperature,min_temperature,max_temperature=convert_temperature([current_temperature,min_temperature,max_temperature],'Kelvin','Celsius')
            humidity=res["main"]["humidity"]
            return {"status":"success","city":city,"weather":weather,"current_temperature":current_temperature,"minimum_temperature":min_temperature,"maximum_temperature":max_temperature,"humidity":humidity}
        else:
            return {"status":"failed","city":city,"weather":"error","current_temperature":"error","minimum_temperature":"error","maximum_temperature":"error","humidity":"error"}
    except Exception as e:
        print(e)
        return {"status":"failed","city":city,"weather":"error","current_temperature":"error","minimum_temperature":"error","maximum_temperature":"error","humidity":"error"}





def get_current_time(city:str)->dict:
    """
    returns the time for the city specified as an argument
    Args:
        city(str): the name of the city for which we want to get the weather
    Retruns:
        dict status, city, time or error message
    """
    try:
        location=get_city_name(city)
        obj=TimezoneFinder()
        timezone=obj.timezone_at(lng=location.longitude,lat=location.latitude)
        tz=pytz.timezone(timezone)
        dt=datetime.now(tz)
        #dt=dt+timedelta(hours=1)
        return {"status":"success","city":city, "time": dt.isoformat()}
    except Exception as e:
        print(e)
        return {"status":"failed","city":city, "time": "err"}
        




root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    description='Tells the current time and weather in a specified city',
    instruction="You are a helpful agent who can answer questions about the current time and weather in cities.",
    tools=[get_current_time,get_current_weather]
)
