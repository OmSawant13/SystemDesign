import sqlite3
import pygeohash as pgh
import math
import time
import os
import uuid
import threading
import random

# --- DATABASE SETUP ---
DB_NAME = "geo_matching.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS drivers (
            driver_id TEXT PRIMARY KEY,
            lat REAL, lon REAL, geohash TEXT,
            status TEXT DEFAULT 'available',
            last_updated REAL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rides (
            ride_id TEXT PRIMARY KEY, rider_id TEXT, driver_id TEXT,
            status TEXT, timestamp REAL
        )
    ''')
    conn.commit()
    conn.close()

# --- GEOHASH & DISTANCE ---
class GeohashService:
    @staticmethod
    def encode_location(lat, lon):
        return pgh.encode(lat, lon, precision=5)

    @staticmethod
    def get_neighbors(geohash):
        neighbors = []
        for direction in ["top", "bottom", "left", "right", "topleft", "topright", "bottomleft", "bottomright"]:
            try: neighbors.append(pgh.get_adjacent(geohash, direction))
            except: pass
        return neighbors

def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371 
    dLat, dLon = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dLat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dLon/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

# --- MATCHING SERVICE (WITH VISUAL SCANNER) ---
class MatchingService:
    @staticmethod
    def get_nearby_drivers_visual(lat, lon):
        rider_geohash = GeohashService.encode_location(lat, lon)
        neighbors = GeohashService.get_neighbors(rider_geohash)
        search_cells = [rider_geohash] + neighbors
        
        print(f"\n🔍 [SYSTEM] Initiating Spatial Index Search...")
        print(f"📍 Rider Geohash: {rider_geohash}")
        print(f"📡 Scanning Grid: {len(search_cells)} cells (Center + Neighbors)")
        print("-" * 50)

        found_drivers = []
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        for i, cell in enumerate(search_cells):
            # Visual Feedback
            prefix = "🏠 [CENTER]" if i == 0 else f"📦 [CELL {i}]"
            print(f"{prefix} Scanning {cell}...", end="\r")
            time.sleep(0.3) # Simulation delay for demo
            
            cursor.execute("SELECT driver_id, lat, lon FROM drivers WHERE status = 'available' AND geohash = ?", (cell,))
            rows = cursor.fetchall()
            
            if rows:
                print(f"{prefix} Scanning {cell}... ✅ FOUND {len(rows)} Driver(s)")
                for row in rows:
                    dist = haversine_distance(lat, lon, row[1], row[2])
                    found_drivers.append({"driver_id": row[0], "dist": dist})
            else:
                print(f"{prefix} Scanning {cell}... ❌ Empty")

        conn.close()
        found_drivers.sort(key=lambda x: x["dist"])
        return found_drivers

    @staticmethod
    def request_ride_visual(rider_id, lat, lon):
        start_time = time.time()
        
        # Phase 1: Grid Search
        nearby_drivers = MatchingService.get_nearby_drivers_visual(lat, lon)

        # Phase 2: Fallback if nothing found
        if not nearby_drivers:
            print("\n⚠️  Grid Search yielded no results. Triggering Radius Fallback (10km)...")
            time.sleep(1)
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT driver_id, lat, lon FROM drivers WHERE status = 'available'")
            for row in cursor.fetchall():
                dist = haversine_distance(lat, lon, row[1], row[2])
                if dist < 10:
                    nearby_drivers.append({"driver_id": row[0], "dist": dist})
            conn.close()
            nearby_drivers.sort(key=lambda x: x["dist"])

        # Phase 3: Assignment
        if nearby_drivers:
            best = nearby_drivers[0]
            print(f"\n🎯 [MATCH] Best Match Found: {best['driver_id']} ({best['dist']:.2f} km)")
            print("⛓️  Executing Atomic SQL Transaction...")
            time.sleep(0.5)

            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            try:
                cursor.execute("UPDATE drivers SET status = 'busy' WHERE driver_id = ? AND status = 'available'", (best['driver_id'],))
                if cursor.rowcount > 0:
                    ride_id = f"RIDE_{str(uuid.uuid4())[:8].upper()}"
                    cursor.execute("INSERT INTO rides (ride_id, rider_id, driver_id, status, timestamp) VALUES (?, ?, ?, ?, ?)",
                                   (ride_id, rider_id, best['driver_id'], "ongoing", time.time()))
                    conn.commit()
                    latency = (time.time() - start_time) * 1000
                    return {"driver_id": best['driver_id'], "dist": best['dist'], "ride_id": ride_id, "latency": latency}
            except:
                conn.rollback()
            finally:
                conn.close()
        
        return None

# --- BACKGROUND SIMULATOR ---
def background_driver_movement():
    while True:
        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT driver_id, lat, lon FROM drivers WHERE status = 'available'")
            drivers = cursor.fetchall()
            conn.close()
            for d_id, d_lat, d_lon in drivers:
                new_lat = d_lat + random.uniform(-0.0004, 0.0004)
                new_lon = d_lon + random.uniform(-0.0004, 0.0004)
                geohash = pgh.encode(new_lat, new_lon, precision=5)
                conn2 = sqlite3.connect(DB_NAME)
                conn2.execute("UPDATE drivers SET lat=?, lon=?, geohash=?, last_updated=? WHERE driver_id=?", 
                              (new_lat, new_lon, geohash, time.time(), d_id))
                conn2.commit()
                conn2.close()
            time.sleep(4)
        except: time.sleep(4)

# --- MAIN INTERFACE ---
def main():
    init_db()
    # Reset and add sample drivers for demo
    conn = sqlite3.connect(DB_NAME)
    conn.execute("DELETE FROM drivers")
    conn.execute("INSERT INTO drivers (driver_id, lat, lon, geohash, status) VALUES (?,?,?,?,?)", ("Driver_Suresh", 19.0760, 72.8777, pgh.encode(19.0760, 72.8777, 5), 'available'))
    conn.execute("INSERT INTO drivers (driver_id, lat, lon, geohash, status) VALUES (?,?,?,?,?)", ("Driver_Ramesh", 19.0770, 72.8780, pgh.encode(19.0770, 72.8780, 5), 'available'))
    conn.execute("INSERT INTO drivers (driver_id, lat, lon, geohash, status) VALUES (?,?,?,?,?)", ("Driver_Kamlesh", 19.1000, 72.9000, pgh.encode(19.1000, 72.9000, 5), 'available'))
    conn.commit()
    conn.close()

    threading.Thread(target=background_driver_movement, daemon=True).start()

    R_LAT, R_LON = 19.0761, 72.8778 # Current User Location

    while True:
        print("\n" + "█"*50)
        print("█  🚀 GEO-MATCHING SYSTEM ENGINE v1.0         █")
        print("█"*50)
        print(f"  [USER_SESSION] ID: Omsawant | LOC: ({R_LAT}, {R_LON})")
        print("-" * 50)
        print("  1. ⚡ REQUEST FASTEST RIDE")
        print("  2. 🌍 VIEW LIVE NETWORK STATUS")
        print("  3. 🧹 CLEAR ALL LOGS")
        print("  4. 🔌 SHUTDOWN")
        print("-" * 50)

        choice = input("Select System Command (1-4): ")

        if choice == '1':
            res = MatchingService.request_ride_visual("User_Omsawant", R_LAT, R_LON)
            if res:
                print("\n" + "✅" * 25)
                print(f"   RIDE BOOKED SUCCESSFULLY!")
                print(f"   Driver  : {res['driver_id']}")
                print(f"   Ride ID : {res['ride_id']}")
                print(f"   Latency : {res['latency']:.1f}ms")
                print("✅" * 25)
            else:
                print("\n❌ System Failure: No drivers available in network.")
            input("\nPress Enter to clear console...")

        elif choice == '2':
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            print("\n--- 📍 LIVE DRIVER NETWORK ---")
            cursor.execute("SELECT driver_id, status, geohash FROM drivers")
            for row in cursor.fetchall():
                icon = "🟢" if row[1] == 'available' else "🔴"
                print(f"{icon} {row[0]:<15} | {row[1]:<10} | Geohash: {row[2]}")
            conn.close()
            input("\nPress Enter to return...")

        elif choice == '3':
            init_db()
            print("\nDatabase scrubbed.")

        elif choice == '4':
            break
        
        os.system('clear' if os.name == 'posix' else 'cls')

if __name__ == "__main__":
    main()
