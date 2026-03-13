import speech_recognition as sr
import pyttsx3
import wikipedia
import webbrowser
import open_meteo
import openmeteo_requests 
import requests_cache
import requests  # For geocoding
from retry_requests import retry

# Initialize recognizer and text-to-speech engine
recognizer = sr.Recognizer()
engine = pyttsx3.init()

# Set voice properties
engine.setProperty("rate", 150)  # Speed of speech
engine.setProperty("volume", 0.9)  # Volume of speech

# Setup the Open-Meteo API client with cache and retry on error
cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)

# Default location for weather queries
default_location = (35.2275, -80.8439)  # Charlotte, NC

def speak(text):
   """Make S.A.I.M speak the given text."""
   engine.say(text)
   engine.runAndWait()

def listen():
   """Listen for a voice command and return it as text."""
   with sr.Microphone() as source:
       print("Listening...")
       recognizer.adjust_for_ambient_noise(source)  # Adjust for ambient noise
       try:
           audio = recognizer.listen(source, timeout=5)  # Set a timeout for listening
           command = recognizer.recognize_google(audio).lower()
           print(f"You said: {command}")
           return command
       except sr.UnknownValueError:
           speak("Sorry, I didn't catch that. Please try again.")
       except sr.RequestError:
           speak("Sorry, there's an issue with the voice recognition service.")
       except Exception as e:
           speak("Sorry, an error occurred while listening.")
           print(f"Listening error: {e}")
   return ""

def get_wikipedia_summary(topic):
   """Fetch a summary from Wikipedia."""
   try:
       summary = wikipedia.summary(topic, sentences=2)
       return summary
   except wikipedia.exceptions.DisambiguationError as e:
       return f"There are multiple topics related to '{topic}': {', '.join(e.options)}. Please be more specific."
   except wikipedia.exceptions.PageError:
       return "I'm sorry, I couldn't find any information on that topic."
   except Exception as e:
       print(f"Wikipedia error: {e}")
       return "I'm sorry, I couldn't find information on that."

def clean_command(command, *keywords):
   """Extract and clean a command by removing specific keywords."""
   for keyword in keywords:
       command = command.replace(keyword, "")
   return command.strip()

def geocode_location(location):
   """Convert a location name to latitude and longitude."""
   api_key = "YOUR_OPENCAGE_API_KEY"  # Replace with your actual API key
   url = f"https://api.opencagedata.com/geocode/v1/json?q={location}&key={api_key}"
   response = requests.get(url)
   data = response.json()
   
   if data['results']:
       lat = data['results'][0]['geometry']['lat']
       lng = data['results'][0]['geometry']['lng']
       return lat, lng
   else:
       return None

def fetch_weather(latitude, longitude):
   """Fetch current weather data for the given latitude and longitude."""
   url = "https://api.open-meteo.com/v1/forecast"
   params = {
       "latitude": latitude,
       "longitude": longitude,
       "current_weather": True,
       "timezone": "America/New_York"
   }
   
       response = requests.get(url, params=params)
       data = response.json()
       
    if "current_weather" in data: 
       current_weather = data["current_weather"]
       temperature = current_weather["temperature"]
       weather_code = current_weather["weathercode"]
       
       return temperature, weather_code 
    else: 
        return None, None 

   except Exception as e:
       print(f"Error fetching weather data: {e}")
       return None, "unavailable", None, None

   def interpret_weather_code(weather_code):
   """Interpret the weather code into a human-readable description."""
   weather_descriptions = {
       0: "Clear sky",
       1: "Mainly clear",
       2: "Partly cloudy",
       3: " Overcast",
       45: "Fog",
       48: "Fog",
       61: "Drizzle",
       63: "Rain",
       80: "Showers",
       95: "Thunderstorm",
       99: "Thunderstorm with hail"
   }
   return weather_descriptions.get(weather_code, "Unknown weather condition")

   def execute_command(command):
   """Execute commands based on the recognized command text."""
   if "hello" in command:
       speak("Hello! How can I assist you today?")
   elif "how are you" in command:
       speak("I'm here to help. Thank you for asking!")
   elif "weather" in command:
       location = clean_command(command, "what is the", "weather in", "tell me the", "current")
       if location:
           coordinates = geocode_location(location) or default_location
           temperature, weather_description, humidity, wind_speed = fetch_weather(*coordinates)
           if temperature is not None:
               speak(f"The current temperature is {temperature} degrees, with {weather_description}. Humidity is {humidity} percent and wind speed is {wind_speed} meters per second.")
           else:
               speak("I'm sorry, I couldn't retrieve the weather information.")
   elif any(phrase in command for phrase in ["what is", "who is", "tell me about"]):
       topic = clean_command(command, "what is", "who is", "tell me about")
       if topic:
           summary = get_wikipedia_summary(topic)
           speak(summary)
       else:
           speak("Please specify what you'd like to know more about.")
   elif "exit" in command or "goodbye" in command:
       speak("Goodbye! Have a great day!")
       return False
   elif "i need help" in command:
       speak("What is your location?")
   elif "charlotte" in command:
       speak("There's a hurricane in progress in Charlotte. I'll get in touch with emergency services to come get you!")
   elif "location" in command:
       speak("I will pinpoint an emergency route based on your location.")
   elif "i have kids" in command:
       speak("Here’s how to keep them secure: stay calm, find a safe place, and keep them close.")
   elif "alert emergency response" in command:
       speak("I will alert emergency response with your step-by-step location.")
   elif "how to keep my kids secure" in command:
       speak("Make sure they are in a safe area, away from any potential hazards, and reassure them that help is on the way.")
   else:
       speak("I'm sorry, I don't have a response for that.")
   return True

# Main loop
if __name__ == "__main__":
   speak("S.A.I.M at your service!")
   running = True
   while running:
       command = listen()
       if command:
          running = execute_command(command)
