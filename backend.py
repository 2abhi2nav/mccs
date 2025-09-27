import random
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# --- Configuration and Data Store ---
STATIONS_LIST = ["Halasuru", "Trinity", "MG Road", "Cubbon Park", "Kempegowda", "KSR City", "Magadi Road"]
STATIONS_DATA = {
    "Halasuru":     {"passenger_count": 0, "capacity": 2},
    "Trinity":      {"passenger_count": 0, "capacity": 2},
    "MG Road":      {"passenger_count": 0, "capacity": 2},
    "Cubbon Park":  {"passenger_count": 0, "capacity": 2},
    "Kempegowda":   {"passenger_count": 0, "capacity": 2},
    "KSR City":     {"passenger_count": 0, "capacity": 2},
    "Magadi Road":  {"passenger_count": 0, "capacity": 2},
}

# NEW: Data structure for managing wheelchair availability
def initialize_wheelchairs():
    """Generates the fleet of wheelchairs from A1 to C9."""
    fleet = {}
    for prefix in ['A', 'B', 'C']:
        for i in range(1, 10):
            wheelchair_id = f"{prefix}{i}"
            fleet[wheelchair_id] = {"available": True}
    return fleet

WHEELCHAIRS = initialize_wheelchairs()

# --- API Endpoints ---

@app.route('/check_station', methods=['POST'])
def check_station():
    data = request.json
    station_name = data.get('destination_station')
    station = STATIONS_DATA.get(station_name, {})
    is_full = station.get("passenger_count", 0) >= station.get("capacity", 2)
    return jsonify({"is_full": is_full})

@app.route('/request_travel', methods=['POST'])
def request_travel():
    # ... (this function remains unchanged from the previous version) ...
    data = request.json
    destination = data.get('destination_station')
    is_emergency = data.get('is_emergency', False)
    
    if is_emergency:
        return jsonify({
            "decision": "PROCEED", "allotted_station": destination,
            "message": "Emergency confirmed. Proceed to destination."
        })

    allotted_station = destination
    min_fill_level = min(d["passenger_count"] for d in STATIONS_DATA.values())
    
    try:
        start_index = STATIONS_LIST.index(destination)
        found_station = False
        for dist in range(1, len(STATIONS_LIST)):
            for direction in [-1, 1]:
                check_index = start_index + (dist * direction)
                if 0 <= check_index < len(STATIONS_LIST):
                    neighbor = STATIONS_LIST[check_index]
                    if STATIONS_DATA[neighbor]["passenger_count"] == min_fill_level:
                        allotted_station = neighbor
                        found_station = True
                        break
            if found_station:
                break
        if not found_station:
            allotted_station = destination
    except ValueError:
        allotted_station = destination
            
    is_reallocated = (allotted_station != destination)
    return jsonify({
        "decision": "REALLOCATE" if is_reallocated else "PROCEED",
        "original_destination": destination, "allotted_station": allotted_station,
        "message": f"Reallocated to {allotted_station}." if is_reallocated else "Proceed to destination."
    })


@app.route('/confirm_travel', methods=['POST'])
def confirm_travel():
    data = request.json
    station_to_update = data.get('allotted_station')
    if station_to_update and station_to_update in STATIONS_DATA:
        STATIONS_DATA[station_to_update]["passenger_count"] += 1
        return jsonify({"status": "success", "message": f"Count for {station_to_update} updated."})
    return jsonify({"status": "error", "message": "Invalid station provided for confirmation."}), 400

# NEW: Endpoint to find and allot an available wheelchair
@app.route('/request_wheelchair', methods=['POST'])
def request_wheelchair():
    # Find the first available wheelchair
    for wheelchair_id, status in WHEELCHAIRS.items():
        if status["available"]:
            # Mark it as unavailable
            WHEELCHAIRS[wheelchair_id]["available"] = False
            
            # Randomly select a coach from A to G
            coach = random.choice(['A', 'B', 'C', 'D', 'E', 'F', 'G'])
            
            print(f"Allotted wheelchair {wheelchair_id} to coach {coach}.") # Server-side log
            return jsonify({
                "wheelchair_id": wheelchair_id,
                "coach": coach
            })
            
    # If the loop finishes, no wheelchairs are available
    return jsonify({"error": "No wheelchairs are currently available."}), 404

# MODIFIED: The reset endpoint now also makes all wheelchairs available again
@app.route('/reset', methods=['POST'])
def reset_simulation():
    for station in STATIONS_DATA:
        STATIONS_DATA[station]["passenger_count"] = 0
    for wheelchair_id in WHEELCHAIRS:
        WHEELCHAIRS[wheelchair_id]["available"] = True
    print("Simulation reset: All station counts and wheelchair statuses have been reset.")
    return jsonify({"status": "Simulation reset successfully"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)