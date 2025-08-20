import os
import json

USER_PROFILE_DIR = "data/user_profiles"

def load_user_profile(user_id):
    os.makedirs(USER_PROFILE_DIR, exist_ok=True)
    filepath = os.path.join(USER_PROFILE_DIR, f"{user_id}.json")
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            return json.load(f)
    else:
        return {"user_id": user_id, "behavior_counts": {}, "nudges_given": []}

def save_user_profile(profile):
    filepath = os.path.join(USER_PROFILE_DIR, f"{profile['user_id']}.json")
    with open(filepath, "w") as f:
        json.dump(profile, f, indent=2)

def update_behavior(user_id, behavior):
    profile = load_user_profile(user_id)
    profile["behavior_counts"][behavior] = profile["behavior_counts"].get(behavior, 0) + 1
    save_user_profile(profile)

def log_nudge(user_id, nudge):
    profile = load_user_profile(user_id)
    profile["nudges_given"].append(nudge)
    save_user_profile(profile)