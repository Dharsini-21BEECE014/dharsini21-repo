from flask import Blueprint, request, jsonify
from app.extensions import mongo
from datetime import datetime

webhook = Blueprint("webhook", __name__)

# Webhook endpoint
@webhook.route("/webhook", methods=["POST"])
def github_webhook():
    data = request.json
    event_type = request.headers.get("X-GitHub-Event")

    if event_type == "push":
        event = {
            "action": "push",
            "author": data["pusher"]["name"],
            "to_branch": data["ref"].split("/")[-1],
            "timestamp": datetime.utcnow()
        }
        mongo.db.events.insert_one(event)

    elif event_type == "pull_request":
        pr = data["pull_request"]
        action = data["action"]

        if action == "closed" and pr["merged"]:
            event = {
                "action": "merge",
                "author": pr["user"]["login"],
                "from_branch": pr["head"]["ref"],
                "to_branch": pr["base"]["ref"],
                "timestamp": datetime.utcnow()
            }
        else:
            event = {
                "action": "pull_request",
                "author": pr["user"]["login"],
                "from_branch": pr["head"]["ref"],
                "to_branch": pr["base"]["ref"],
                "timestamp": datetime.utcnow()
            }

        mongo.db.events.insert_one(event)

    return jsonify({"status": "success"}), 200


# Events API for UI
@webhook.route("/events", methods=["GET"])
def get_events():
    events = list(mongo.db.events.find({}, {"_id": 0}).sort("timestamp", -1))
    return jsonify(events)