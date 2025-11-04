from datetime import datetime, timedelta

def due_renewal(user):  # demo heuristic
    if user.get("has_vehicle"): 
        # pretend renewal due in 4 days
        return {"id":"scn-renew","title":"Vehicle renewal in 4 days",
                "why":["expiring","vehicle renewal helper"], "action":"renew",
                "loyalty_points":25, "detail":"We pre-filled your renewal to 1-tap."}
    return None

def evening_family(user, area):
    if user.get("has_family") and area in ("West Bay","Lusail","Katara","Corniche"):
        return {"id":"scn-family","title":"Family activity nearby",
                "why":["family-friendly",f"near {area}"],"action":"book",
                "loyalty_points":25,"detail":"Kid-friendly option close to you tonight."}
    return None

def generate(user, area, now=None):
    now = now or datetime.now()
    ideas = []
    if now.hour >= 16: ideas.append(evening_family(user, area))
    ideas.append(due_renewal(user))
    return [x for x in ideas if x]
