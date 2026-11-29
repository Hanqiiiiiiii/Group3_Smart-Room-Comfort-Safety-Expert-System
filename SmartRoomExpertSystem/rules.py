# ==========================================
# 1. KNOWLEDGE BASE
# ==========================================

# Each rule contains:
# name       = Rule ID
# conditions = Facts required to activate rule
# add        = New fact produced
# priority   = Higher number executes first

RULES = [
    {
        "name": "R1",
        "conditions": {"temperature_high"},
        "add": "cooling_needed",
        "priority": 5,
        "conclusion": "Room temperature is high.",
        "recommendation": "Turn on a fan or air conditioner.",
        "severity": "Warning"
    },

    {
        "name": "R2",
        "conditions": {"temperature_low"},
        "add": "heating_needed",
        "priority": 3,
        "conclusion": "Room temperature is low.",
        "recommendation": "Reduce cooling or increase room temperature.",
        "severity": "Advisory"
    },

    {
        "name": "R3",
        "conditions": {"temperature_warm", "humidity_high"},
        "add": "hot_humid_discomfort",
        "priority": 7,
        "conclusion": "The room is hot and humid.",
        "recommendation": "Improve ventilation and reduce humidity.",
        "severity": "Warning"
    },

    {
        "name": "R4",
        "conditions": {"studying", "lighting_low"},
        "add": "study_lighting_insufficient",
        "priority": 4,
        "conclusion": "Lighting may be insufficient for studying.",
        "recommendation": "Increase lighting for better visibility.",
        "severity": "Advisory"
    },

    {
        "name": "R5",
        "conditions": {"sleeping", "lighting_high"},
        "add": "sleep_lighting_excessive",
        "priority": 3,
        "conclusion": "Lighting may disturb sleep.",
        "recommendation": "Dim or switch off unnecessary lights.",
        "severity": "Advisory"
    },

    {
        "name": "R6",
        "conditions": {"shared_room", "crowded", "temperature_warm"},
        "add": "crowded_warm_room",
        "priority": 6,
        "conclusion": "The occupied room may be uncomfortable.",
        "recommendation": "Improve cooling and check ventilation.",
        "severity": "Warning"
    },

    {
        "name": "R7",
        "conditions": {"room_empty", "temperature_below_29"},
        "add": "energy_saving_opportunity",
        "priority": 2,
        "conclusion": "The room is reported as unoccupied.",
        "recommendation": "Switch off unnecessary cooling equipment.",
        "severity": "Advisory"
    },

    {
        "name": "R8",
        "conditions": {"humidity_low"},
        "add": "dry_air_discomfort",
        "priority": 3,
        "conclusion": "Room humidity is very low.",
        "recommendation": "Consider increase indoor humidity.",
        "severity": "Advisory"
    },

    {
        "name": "R9",
        "conditions": {"temperature_extreme"},
        "add": "extreme_heat_alert",
        "priority": 10,
        "conclusion": "Very high room temperature detected.",
        "recommendation": "Reduce heat exposure and improve cooling.",
        "severity": "Critical"
    },

    {
        "name": "R10",
        "conditions": {"humidity_very_high"},
        "add": "moisture_warning",
        "priority": 6,
        "conclusion": "Indoor humidity is high.",
        "recommendation": "Improve ventilation and reduce moisture.",
        "severity": "Warning"
    },

    {
        "name": "R11",
        "conditions": {"prefers_bright", "lighting_below_50"},
        "add": "lighting_preference_unmet",
        "priority": 3,
        "conclusion": "Lighting is below the user's preference.",
        "recommendation": "Increase room lighting.",
        "severity": "Advisory"
    },

    {
        "name": "R12",
        "conditions": {"motion_detected", "room_empty"},
        "add": "unexpected_motion",
        "priority": 5,
        "conclusion": "Motion detected in a reportedly empty room.",
        "recommendation": "Check whether someone has entered the room.",
        "severity": "Advisory"
    },

    {
        "name": "R13",
        "conditions": {"hot_humid_discomfort"},
        "add": "comfort_improvement_required",
        "priority": 8,
        "conclusion": "Combined heat and humidity may reduce comfort.",
        "recommendation": "Prioritise cooling and moisture control.",
        "severity": "Warning"
    },
    
    {
        "name": "R14",
        "conditions": {"extreme_heat_alert"},
        "add": "urgent_cooling_attention",
        "priority": 9,
        "conclusion": "Extreme heat requires prompt attention.",
        "recommendation": "Move to a cooler area if necessary.",
        "severity": "Critical"
    }
]


# ==========================================
# 2. FACT GENERATION
# ==========================================

def generate_facts(sensor, user):

    temperature = float(sensor["temperature"])
    humidity = float(sensor["humidity"])
    brightness = float(sensor["brightness"])
    motion = int(sensor["motion"])

    room_type = user["room_type"]
    activity = user["activity"]
    people = int(user["people"])
    lighting = user["lighting_preference"]

    facts = set()

    # Temperature classification
    if temperature >= 35:
        facts.add("temperature_extreme")
        facts.add("temperature_high")
        facts.add("temperature_warm")

    elif temperature > 30:
        facts.add("temperature_high")
        facts.add("temperature_warm")

    elif temperature > 28:
        facts.add("temperature_warm")

    elif temperature < 20:
        facts.add("temperature_low")

    else:
        facts.add("temperature_normal")

    if temperature < 29:
        facts.add("temperature_below_29")

    # Humidity classification
    if humidity > 75:
        facts.add("humidity_very_high")
        facts.add("humidity_high")

    elif humidity > 70:
        facts.add("humidity_high")

    elif humidity < 30:
        facts.add("humidity_low")

    else:
        facts.add("humidity_normal")

    # Lighting classification
    if brightness < 35:
        facts.add("lighting_low")

    elif brightness > 60:
        facts.add("lighting_high")

    else:
        facts.add("lighting_normal")

    if brightness < 50:
        facts.add("lighting_below_50")

    # Motion detection
    if motion == 1:
        facts.add("motion_detected")
    else:
        facts.add("no_motion")

    # Room type
    if room_type in ["Office", "Classroom"]:
        facts.add("shared_room")
    else:
        facts.add("personal_room")

    # Activity
    if activity == "Studying/Working":
        facts.add("studying")

    elif activity == "Sleeping":
        facts.add("sleeping")

    elif activity == "Resting":
        facts.add("resting")

    else:
        facts.add("other_activity")

    # Number of people
    if people == 0:
        facts.add("room_empty")
    else:
        facts.add("room_occupied")

    if people >= 8:
        facts.add("crowded")

    # Lighting preference
    if lighting == "Bright":
        facts.add("prefers_bright")

    elif lighting == "Dim":
        facts.add("prefers_dim")

    else:
        facts.add("prefers_normal")

    return facts


# ==========================================
# 3. RULE MATCHING
# ==========================================

def matching_rules(rules, facts):

    agenda = []

    for rule in rules:

        if (
            rule["conditions"].issubset(facts)
            and rule["add"] not in facts
        ):
            agenda.append(rule)

    return agenda


# ==========================================
# 4. CONFLICT RESOLUTION
# ==========================================

def select_rule(agenda):

    # Highest priority first
    # Rule ID breaks ties consistently

    return sorted(
        agenda,
        key=lambda rule: (
            -rule["priority"],
            rule["name"]
        )
    )[0]


# ==========================================
# 5. FORWARD CHAINING INFERENCE ENGINE
# ==========================================

def forward_chaining(initial_facts):

    facts = set(initial_facts)

    fired_rules = []
    reasoning_trace = []

    while True:

        # MATCH
        agenda = matching_rules(RULES, facts)

        # STOP if no rule is eligible
        if not agenda:
            break

        # SELECT
        selected = select_rule(agenda)

        # EXECUTE and UPDATE working memory
        new_fact = selected["add"]
        facts.add(new_fact)

        fired_rules.append(selected)

          # Record the reasoning process
        reasoning_trace.append({
            "rule": selected["name"],
            "required_facts": sorted(
                selected["conditions"]
            ),
            "new_fact": new_fact
        })

    return facts, fired_rules, reasoning_trace


# ==========================================
# 6. MAIN EXPERT SYSTEM FUNCTION
# ==========================================

def evaluate_rules(sensor, user):

    # Step 1: Generate initial facts
    initial_facts = generate_facts(sensor, user)

    # Step 2: Run forward chaining
    final_facts, fired_rules, trace = forward_chaining(
        initial_facts
    )

    # Step 3: Prepare explanations
    triggered = []

    for rule in fired_rules:

        triggered.append({
            "rule_id": rule["name"],
            "condition": " AND ".join(
                sorted(rule["conditions"])
            ),
            "conclusion": rule["conclusion"],
            "recommendation": rule["recommendation"],
            "severity": rule["severity"]
        })

    # Step 4: Determine overall status
    if any(
        r["severity"] == "Critical"
        for r in triggered
    ):
        status = "Critical"

    elif any(
        r["severity"] == "Warning"
        for r in triggered
    ):
        status = "Warning"

    elif triggered:
        status = "Advisory"

    else:
        status = "Comfortable"

    return {
        "overall_status": status,
        "triggered_rules": triggered,
        "total_rules": len(triggered),
        "initial_facts": sorted(initial_facts),
        "final_facts": sorted(final_facts),
        "reasoning_trace": trace
    }
