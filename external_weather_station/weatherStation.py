import openmeteo_requests

import pandas as pd
import requests_cache
import json
from retry_requests import retry
from myMQTT import MyMQTT

class WeatherStation:

	def __init__(self, configurationFile):
		self.configurationFile = configurationFile
		self.settings = json.load(open(self.configurationFile))
		self.url = self.settings["meteo_website_url"]
		self.params = self.settings["params"]

		self.current_snow_level = None
		self.current_temperature = None

	def request_forecast(self):

		# Setup the Open-Meteo API client with cache and retry on error
		cache_session = requests_cache.CachedSession('.cache', expire_after = 3600)
		retry_session = retry(cache_session, retries = 5, backoff_factor = 0.2)
		openmeteo = openmeteo_requests.Client(session = retry_session)

		responses = openmeteo.weather_api(self.url, params = self.params)
		response  = responses[0]
		hourly = response.Hourly()
		hourly_temperature_2m = hourly.Variables(0).ValuesAsNumpy()
		hourly_snow_depth = hourly.Variables(1).ValuesAsNumpy()
		hourly_precipitation_probability = hourly.Variables(2).ValuesAsNumpy()
		hourly_rain = hourly.Variables(3).ValuesAsNumpy()
		hourly_snowfall = hourly.Variables(4).ValuesAsNumpy()

		hourly_data = {
			"date": pd.date_range(
				start = pd.to_datetime(hourly.Time(), unit = "s", utc = True),
				end =  pd.to_datetime(hourly.TimeEnd(), unit = "s", utc = True),
				freq = pd.Timedelta(seconds = hourly.Interval()),
				inclusive = "left"
				)
			}

		hourly_data["temperature_2m"] = hourly_temperature_2m
		hourly_data["snow_depth"] = hourly_snow_depth
		hourly_data["precipitation_probability"] = hourly_precipitation_probability
		hourly_data["rain"] = hourly_rain
		hourly_data["snowfall"] = hourly_snowfall

		return pd.DataFrame(data = hourly_data)

	def notify(self, topic, payload):
		pass


if __name__ == "__main__":

	weatherStation = WeatherStation("config-esternal_weather_station.json")
	weatherStation.request_forecast()

