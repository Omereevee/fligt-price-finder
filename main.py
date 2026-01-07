"""
PROJECT: Flight Price Drop Hunter
GOAL:
1. Get an OAuth2 Token from Amadeus.
2. Search for the cheapest flight for a specific route/date.
3. Compare the price to your budget.
4. If it's a "deal," send an SMS via Twilio.
"""

import os
import requests
from twilio.rest import Client
from dotenv import load_dotenv

load_dotenv()

# --- STEP 1: CONFIGURATION ---
# TODO: Get your API Keys from Amadeus (https://developers.amadeus.com/)
# and Twilio (https://www.twilio.com/)

AMADEUS_API_KEY = os.getenv("AMADEUS_API_KEY")
AMADEUS_SECRET = os.getenv("AMADEUS_SECRET")
TWILIO_SID = os.getenv("TWILIO_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
SENDER_PHONE_NUM = os.getenv("SENDER_PHONE_NUM")
RECIPIENT_PHONE_NUM = os.getenv("RECIPIENT_PHONE_NUM")
messaging_service_sid = os.getenv("messaging_service_sid")

client = Client(TWILIO_SID, TWILIO_AUTH_TOKEN)

# Flight Parameters
ORIGIN = "LON"
DESTINATION = "NYC"
DEPART_DATE = "2026-06-15" # Hint: Ensure this is a future date
BUDGET_THRESHOLD = 750

def get_new_access_token():
    """
    HINT: Unlike the Stock project, Amadeus uses OAuth2.
    You must make a POST request to:
    https://test.api.amadeus.com/v1/security/oauth2/token

    The body of the request (data) must include:
    'grant_type': 'client_credentials'
    'client_id': your_api_key
    'client_secret': your_secret
    """
    data = {
        "grant_type" : "client_credentials",
        'client_id': AMADEUS_API_KEY,
        'client_secret': AMADEUS_SECRET
    }

    headder = {
        "Content-Type": "application/x-www-form-urlencoded"
    }

    response = requests.post(url="https://test.api.amadeus.com/v1/security/oauth2/token",headers=headder,data=data)
    access_token = response.json()["access_token"]
    return access_token


def find_cheap_flights(token):
    """
    HINT: Use the 'token' in the Header for a GET request.
    Endpoint: https://test.api.amadeus.com/v2/shopping/flight-offers

    Header format: {"Authorization": f"Bearer {token}"}
    Params needed: originLocationCode, destinationLocationCode, departureDate, adults, currencyCode
    """

    params = {
        "originLocationCode": ORIGIN,
        'destinationLocationCode':DESTINATION,
        "departureDate":DEPART_DATE,
        "adults":1,
        "currencyCode":"USD",
    }

    # TODO: Make the GET request and return the JSON data.
    response = requests.get(url="https://test.api.amadeus.com/v2/shopping/flight-offers", headers={"Authorization": f"Bearer {token}"},params=params)
    response.raise_for_status()
    flight_data = response.json()
    return flight_data



# --- STEP 2: MAIN EXECUTION ---

# TODO: 1. Call get_new_access_token() and save it to a variable.

access_token = get_new_access_token()

# TODO: 2. Call find_cheap_flights() using that token.

flight_data = find_cheap_flights(access_token)

# TODO: 3. Parse the price.
# Hint: The price is usually found deep in the dictionary:
# flight_data["data"][0]["price"]["total"]
# Don't forget to convert it to a float()!

price = float(flight_data["data"][0]["price"]["total"])


# TODO: 4. Logical Comparison.
# If the price is less than or equal to BUDGET_THRESHOLD:
#    - Initialize the Twilio Client.
#    - Create and send a message with the Route, Date, and Price.
# Else:
#    - Print a message saying "No deals today."

if price <= BUDGET_THRESHOLD:
    message = client.messages.create(
        messaging_service_sid=messaging_service_sid,
        body=f'The flight from {ORIGIN} to {DESTINATION} on {DEPART_DATE} is on a deal !!! its lesss than {BUDGET_THRESHOLD} dollars!!!!',
        from_=f"{SENDER_PHONE_NUM}",
        to=f"{RECIPIENT_PHONE_NUM}")
else:
    print("No deals today.")