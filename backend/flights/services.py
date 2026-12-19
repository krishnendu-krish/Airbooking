import os,requests
def get_live_flight_status(flight):
    key=os.getenv("AIRLABS_API_KEY")
    if not key: return {"status":flight.status,"source":"stored","live":False}
    try:
        response=requests.get("https://airlabs.co/api/v9/flight",params={"api_key":key,"flight_iata":flight.flight_number},timeout=5); response.raise_for_status()
        payload=response.json().get("response") or {}
        if payload.get("status"): return {"status":payload["status"],"source":"airlabs","live":True}
    except requests.RequestException: pass
    return {"status":flight.status,"source":"stored","live":False}
