from flask import Flask, jsonify, send_from_directory
import sqlite3, pygeohash as pgh, math, time, uuid, threading, random, os

app = Flask(__name__, static_folder='.')
DB_NAME = "geo_matching.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS drivers (
        driver_id TEXT PRIMARY KEY, lat REAL, lon REAL, geohash TEXT,
        status TEXT DEFAULT 'available', last_updated REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS rides (
        ride_id TEXT PRIMARY KEY, rider_id TEXT, driver_id TEXT, status TEXT, timestamp REAL)''')
    c.execute("SELECT count(*) FROM drivers")
    if c.fetchone()[0] == 0:
        for name, lat, lon in [("Driver_Suresh", 19.0760, 72.8777),
                                ("Driver_Ramesh", 19.0770, 72.8785),
                                ("Driver_Kamlesh", 19.1000, 72.9100)]:
            gh = pgh.encode(lat, lon, precision=5)
            c.execute("INSERT INTO drivers VALUES (?,?,?,?,'available',?)", (name, lat, lon, gh, time.time()))
    conn.commit()
    conn.close()

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dLat, dLon = math.radians(lat2-lat1), math.radians(lon2-lon1)
    a = math.sin(dLat/2)**2 + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dLon/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

def background_movement():
    while True:
        try:
            conn = sqlite3.connect(DB_NAME)
            rows = conn.execute("SELECT driver_id, lat, lon FROM drivers WHERE status='available'").fetchall()
            conn.close()
            for d_id, lat, lon in rows:
                new_lat = lat + random.uniform(-0.0004, 0.0004)
                new_lon = lon + random.uniform(-0.0004, 0.0004)
                gh = pgh.encode(new_lat, new_lon, precision=5)
                c2 = sqlite3.connect(DB_NAME)
                c2.execute("UPDATE drivers SET lat=?,lon=?,geohash=?,last_updated=? WHERE driver_id=?",
                           (new_lat, new_lon, gh, time.time(), d_id))
                c2.commit(); c2.close()
            time.sleep(4)
        except: time.sleep(4)

def background_ride_completion():
    """After 30 sec, mark ride as completed and driver as available again."""
    while True:
        try:
            cutoff = time.time() - 30  # 30 seconds ago
            conn = sqlite3.connect(DB_NAME)
            # Find rides older than 30 sec that are still ongoing
            expired = conn.execute(
                "SELECT ride_id, driver_id FROM rides WHERE status='ongoing' AND timestamp < ?",
                (cutoff,)
            ).fetchall()
            for ride_id, driver_id in expired:
                conn.execute("UPDATE rides SET status='completed' WHERE ride_id=?", (ride_id,))
                conn.execute("UPDATE drivers SET status='available' WHERE driver_id=?", (driver_id,))
                print(f"\n  🔄 Ride {ride_id} completed → {driver_id} is AVAILABLE again")
            if expired:
                conn.commit()
            conn.close()
            time.sleep(5)
        except: time.sleep(5)

def match_and_book_terminal(rider_lat, rider_lon):
    """The full matching logic — all steps print to terminal."""
    start = time.time()
    print("\n" + "═"*55)
    print("   🚀  GEO-MATCH ENGINE — NEW RIDE REQUEST")
    print("═"*55)
    time.sleep(0.3)

    # PHASE 1: Encode rider location
    print("\n[PHASE 1] Encoding rider location into Geohash...")
    time.sleep(0.5)
    rider_gh = pgh.encode(rider_lat, rider_lon, precision=5)
    print(f"  ✅ Rider coords ({rider_lat}, {rider_lon})")
    print(f"  ✅ Geohash Cell → {rider_gh}")
    time.sleep(0.4)

    # PHASE 2: Compute neighbors
    print("\n[PHASE 2] Computing 8 neighboring geohash cells...")
    time.sleep(0.4)
    directions = ["top","bottom","left","right","topleft","topright","bottomleft","bottomright"]
    neighbors = []
    for d in directions:
        try:
            n = pgh.get_adjacent(rider_gh, d)
            neighbors.append(n)
            print(f"  📦 {d:<12} → {n}")
            time.sleep(0.15)
        except: pass
    search_cells = [rider_gh] + neighbors
    print(f"\n  Total scan grid: {len(search_cells)} cells")
    time.sleep(0.3)

    # PHASE 3: Scan each cell
    print("\n[PHASE 3] Scanning geohash grid for available drivers...")
    time.sleep(0.4)
    found = []
    conn = sqlite3.connect(DB_NAME)
    for i, cell in enumerate(search_cells):
        label = "🏠 CENTER" if i == 0 else f"📦 CELL {i:02d}"
        time.sleep(0.3)
        rows = conn.execute(
            "SELECT driver_id, lat, lon FROM drivers WHERE status='available' AND geohash=?", (cell,)
        ).fetchall()
        if rows:
            print(f"  {label}  [{cell}]  ✅  {len(rows)} driver(s) found!")
            for r in rows:
                dist = haversine(rider_lat, rider_lon, r[1], r[2])
                found.append({"driver_id": r[0], "dist": dist})
        else:
            print(f"  {label}  [{cell}]  ─  empty")
    conn.close()

    # Fallback
    if not found:
        print("\n  ⚠️  No drivers in grid. Trying radius fallback (10km)...")
        time.sleep(0.5)
        conn = sqlite3.connect(DB_NAME)
        rows = conn.execute("SELECT driver_id, lat, lon FROM drivers WHERE status='available'").fetchall()
        conn.close()
        for r in rows:
            dist = haversine(rider_lat, rider_lon, r[1], r[2])
            if dist < 10: found.append({"driver_id": r[0], "dist": dist})
        found.sort(key=lambda x: x["dist"])
        print(f"  Fallback result: {len(found)} driver(s)")

    # PHASE 4: Rank
    print("\n[PHASE 4] Ranking drivers by distance...")
    found.sort(key=lambda x: x["dist"])
    time.sleep(0.4)
    for i, d in enumerate(found):
        tag = "🥇 BEST" if i == 0 else f"   #{i+1}"
        print(f"  {tag}: {d['driver_id']}  →  {d['dist']:.3f} km")
        time.sleep(0.15)

    if not found:
        print("\n  ❌ No drivers available. Booking failed.")
        print("═"*55)
        return None

    best = found[0]

    # PHASE 5: Book
    print(f"\n[PHASE 5] Booking {best['driver_id']}...")
    time.sleep(0.5)
    conn = sqlite3.connect(DB_NAME)
    try:
        conn.execute("UPDATE drivers SET status='busy' WHERE driver_id=? AND status='available'", (best['driver_id'],))
        ride_id = f"RIDE_{str(uuid.uuid4())[:8].upper()}"
        conn.execute("INSERT INTO rides (ride_id, rider_id, driver_id, status, timestamp) VALUES (?,?,?,?,?)",
                     (ride_id, "User_Omsawant", best['driver_id'], "ongoing", time.time()))
        conn.commit()
        latency = round((time.time() - start) * 1000, 1)
        print(f"  ✅ Driver status set → BUSY")
        print(f"  ✅ Ride committed to database")
        print(f"\n{'█'*55}")
        print(f"  🎉  RIDE BOOKED SUCCESSFULLY!")
        print(f"  Driver  : {best['driver_id']}")
        print(f"  Ride ID : {ride_id}")
        print(f"  Distance: {best['dist']:.3f} km")
        print(f"  Latency : {latency} ms")
        print(f"{'█'*55}\n")
        return {"driver": best['driver_id'], "ride_id": ride_id,
                "dist": round(best['dist'], 3), "latency": latency}
    except Exception as e:
        conn.rollback()
        print(f"  ❌ Transaction Error: {e}")
        return None
    finally:
        conn.close()

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

# --- PDF REQUIRED APIs ---

@app.route('/updateLocation', methods=['POST'])
def update_location():
    """Driver updates their real-time GPS location."""
    from flask import request
    data = request.get_json()
    driver_id = data.get('driver_id')
    lat = data.get('lat')
    lon = data.get('lon')
    if not all([driver_id, lat, lon]):
        return jsonify({"error": "driver_id, lat, lon required"}), 400
    gh = pgh.encode(lat, lon, precision=5)
    conn = sqlite3.connect(DB_NAME)
    conn.execute(
        "UPDATE drivers SET lat=?, lon=?, geohash=?, last_updated=? WHERE driver_id=?",
        (lat, lon, gh, time.time(), driver_id)
    )
    conn.commit()
    conn.close()
    print(f"\n  📍 [/updateLocation] {driver_id} → ({lat}, {lon}) | geohash: {gh}")
    return jsonify({"status": "updated", "driver_id": driver_id, "geohash": gh})

@app.route('/requestRide', methods=['POST'])
def request_ride():
    """Rider requests a ride — triggers full matching engine."""
    from flask import request
    data = request.get_json()
    rider_id = data.get('rider_id', 'User_Omsawant')
    lat = data.get('lat', 19.0761)
    lon = data.get('lon', 72.8778)
    result = match_and_book_terminal(lat, lon)
    if result:
        return jsonify(result)
    return jsonify({"error": "No drivers available"}), 404

@app.route('/nearbyDrivers', methods=['GET'])
def nearby_drivers():
    """Returns list of nearby available drivers for a given location."""
    from flask import request
    lat = float(request.args.get('lat', 19.0761))
    lon = float(request.args.get('lon', 72.8778))
    rider_gh = pgh.encode(lat, lon, precision=5)
    directions = ["top","bottom","left","right","topleft","topright","bottomleft","bottomright"]
    neighbors = []
    for d in directions:
        try: neighbors.append(pgh.get_adjacent(rider_gh, d))
        except: pass
    search_cells = [rider_gh] + neighbors
    conn = sqlite3.connect(DB_NAME)
    placeholders = ','.join(['?'] * len(search_cells))
    rows = conn.execute(
        f"SELECT driver_id, lat, lon, geohash FROM drivers WHERE status='available' AND geohash IN ({placeholders})",
        search_cells
    ).fetchall()
    conn.close()
    drivers = [{"driver_id": r[0], "lat": r[1], "lon": r[2],
                "geohash": r[3], "distance_km": round(haversine(lat, lon, r[1], r[2]), 3)}
               for r in rows]
    drivers.sort(key=lambda x: x['distance_km'])
    print(f"\n  🔍 [/nearbyDrivers] Found {len(drivers)} driver(s) near ({lat}, {lon})")
    return jsonify({"rider_location": {"lat": lat, "lon": lon}, "nearby_drivers": drivers})

# UI alias
@app.route('/book', methods=['POST'])
def book():
    result = match_and_book_terminal(19.0761, 72.8778)
    if result:
        return jsonify(result)
    return jsonify({"error": "No drivers found"}), 404

if __name__ == '__main__':
    init_db()
    threading.Thread(target=background_movement, daemon=True).start()
    threading.Thread(target=background_ride_completion, daemon=True).start()
    print("🚀 Server running → http://localhost:8080")
    print("   Open the link above in your browser and click BOOK RIDE\n")
    app.run(debug=False, threaded=True, port=8080)
