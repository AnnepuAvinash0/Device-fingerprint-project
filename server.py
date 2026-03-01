from flask import Flask, request, jsonify, render_template
import json
import os
from datetime import datetime

app = Flask(__name__)

DATABASE_FILE = "database.json"


def ensure_database():
    if not os.path.exists(DATABASE_FILE):
        save_database([])


def load_database():
    with open(DATABASE_FILE, "r") as db_file:
        data = json.load(db_file)
    return data


def save_database(data):
    with open(DATABASE_FILE, "w") as db_file:
        json.dump(data, db_file, indent=4)


def calculate_confidence(old, new):
    total_fields = len(new)
    matched_fields = []

    for key, value in new.items():
        if key in old and old[key] == value:
            matched_fields.append(key)

    confidence = (len(matched_fields) / total_fields) * 100
    return confidence, matched_fields


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/collect", methods=["POST"])
def collect():
    ensure_database()

    new_data = request.json
    new_data["ip"] = request.remote_addr
    new_data["timestamp"] = str(datetime.now())

    db = load_database()

    best_match = {"confidence": 0, "matched_fields": []}

    for record in db:
        confidence, matched = calculate_confidence(record, new_data)
        if confidence > best_match["confidence"]:
            best_match = {
                "confidence": confidence,
                "matched_fields": matched
            }

    db.append(new_data)
    save_database(db)

    return jsonify({
        "Best Match Confidence (%)": round(best_match["confidence"], 2),
        "Matched Fields": best_match["matched_fields"],
        "Total Stored Devices": len(db)
    })


if __name__ == "__main__":
    ensure_database()
    app.run(host="0.0.0.0", port=5000)