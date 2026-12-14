"""AWS Lambda Alexa custom-skill endpoint example.

Set API_BASE_URL to your HTTPS Cloud Run service. The skill must be configured
with this Lambda ARN as its endpoint. Uses Python standard library only.
"""
import json
import os
from urllib.request import urlopen
from urllib.parse import quote

BASE = os.getenv("API_BASE_URL", "").rstrip("/")


def speak(text, end=True):
    return {"version": "1.0", "response": {"outputSpeech": {"type": "PlainText", "text": text}, "shouldEndSession": end}}


def fetch(path):
    if not BASE.startswith("https://"):
        raise ValueError("Set API_BASE_URL to your HTTPS backend")
    with urlopen(BASE + path, timeout=8) as response:
        return json.load(response)


def lambda_handler(event, context):
    request = event.get("request", {})
    kind = request.get("type")
    intent = request.get("intent", {}).get("name", "")
    try:
        if kind == "LaunchRequest":
            return speak("Welcome to Pantry Assistant. Ask what's in my pantry, or what should I buy?", False)
        if intent == "ListPantryIntent":
            data = fetch("/items")
            return speak("Your pantry has " + ", ".join(f'{i["quantity"]:g} {i["unit"]} of {i["name"]}' for i in data) if data else "Your pantry is empty.")
        if intent == "RecommendationsIntent":
            data = fetch("/recommendations")
            names = list(dict.fromkeys(i["item"] for i in data["suggestions"]))
            return speak("You may need " + ", ".join(names) if names else "You're all set for now.")
        if intent in ("AMAZON.HelpIntent",):
            return speak("Try asking what is in my pantry, or what should I buy?", False)
        if intent in ("AMAZON.CancelIntent", "AMAZON.StopIntent") or kind == "SessionEndedRequest":
            return speak("Goodbye!")
        return speak("Sorry, I didn't understand that. Try asking what's in my pantry.")
    except Exception:
        return speak("I'm having trouble reaching your pantry right now. Please try again later.")
