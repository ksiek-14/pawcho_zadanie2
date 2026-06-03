import datetime
import requests
from flask import Flask, render_template, request

app = Flask(__name__)
PORT = 8080
AUTHOR = "Krzysztof Charuk"

CITIES = {
    "Polska - Warszawa": {"lat": 52.2297, "lon": 21.0122},
    "Wielka Brytania - Londyn": {"lat": 51.5085, "lon": -0.1257},
    "Japonia - Tokio": {"lat": 35.6895, "lon": 139.6917},
    "USA - Nowy Jork": {"lat": 40.7128, "lon": -74.0060},
    "Australia - Sydney": {"lat": -33.8688, "lon": 151.2093}
}

# spełnienie wymogu 1a: zostawienie w logach informacji o starcie aplikacji
# korzystam z flush=True zeby log od razu trafił do strumienia wyjściowego kontenera Dockera
startup_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
print(f"[{startup_time}] Uruchomiono aplikację. Autor: {AUTHOR}. Nasłuchiwanie na porcie: {PORT}", flush=True)

@app.route("/", methods=["GET", "POST"])
def index():
    weather = None
    selected_city = None

    if request.method == "POST":
        selected_city = request.form.get("city")
        if selected_city in CITIES:
            coords = CITIES[selected_city]
            # uzywam darmowego API Open-Meteo
            url = f"https://api.open-meteo.com/v1/forecast?latitude={coords['lat']}&longitude={coords['lon']}&current_weather=true"
            response = requests.get(url)

            if response.status_code == 200:
                data = response.json()
                weather = {
                    "temp": data["current_weather"]["temperature"],
                    "wind": data["current_weather"]["windspeed"],
                    "time": data["current_weather"]["time"].replace("T", " ")
                }

    return render_template("index.html", cities=CITIES.keys(), weather=weather, selected_city=selected_city)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
