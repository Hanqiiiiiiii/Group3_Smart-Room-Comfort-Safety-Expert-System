
# dashboard.py
# Smart Room Comfort & Safety Expert System

import streamlit as st
import requests
from rules import evaluate_rules


# ==========================================
# 1. CONFIGURATION
# ==========================================

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Smart Room Expert System",
    page_icon="🏠",
    layout="wide"
)

st.title("🏠 Smart Room Comfort & Safety Expert System")
st.caption("IoT Monitoring and Rule-Based Expert Diagnosis")

# Store the diagnosis result
if "diagnosis_result" not in st.session_state:
    st.session_state.diagnosis_result = None


# ==========================================
# 2. GET SENSOR DATA FROM FASTAPI
# ==========================================

def get_sensor_data():

    try:
        response = requests.get(
            API_URL + "/latest",
            timeout=5
        )

        response.raise_for_status()
        data = response.json()

        if "temperature" not in data:
            return None

        return data

    except (requests.RequestException, ValueError):
        return None


# ==========================================
# 3. LIVE SENSOR MONITORING
# ==========================================

@st.fragment(run_every="2s")
def live_monitoring():

    data = get_sensor_data()

    if data is None:
        st.warning(
            "Waiting for sensor data. "
            "Please check Pico WH and FastAPI."
        )
        return

    st.success("Sensor data received successfully.")

    # Display sensor values
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "🌡️ Temperature",
        f"{data['temperature']:.1f} °C"
    )

    col2.metric(
        "💧 Humidity",
        f"{data['humidity']:.1f} %"
    )

    col3.metric(
        "☀️ Brightness",
        f"{data['brightness']:.1f} %"
    )

    col4.metric(
        "🚶 Motion",
        "Detected" if data["motion"] else "No Motion"
    )

    st.caption(
        f"LDR Raw: {data['light_raw']}"
    )


st.header("1. Live Sensor Monitoring")

live_monitoring()

st.divider()


# ==========================================
# 4. USER INPUT FORM
# ==========================================

st.header("2. Room Information")

with st.form("room_form"):

    room_type = st.selectbox(
        "Room Type",
        [
            "Bedroom",
            "Office",
            "Classroom",
            "Living Room"
        ]
    )

    activity = st.selectbox(
        "Current Activity",
        [
            "Resting",
            "Studying/Working",
            "Sleeping",
            "Other"
        ]
    )

    people = st.number_input(
        "Number of People",
        min_value=0,
        max_value=100,
        value=1,
        step=1
    )

    lighting = st.selectbox(
        "Lighting Preference",
        [
            "Normal",
            "Bright",
            "Dim"
        ]
    )

    analyze = st.form_submit_button(
        "🔍 Analyze Room Conditions",
        type="primary"
    )


# ==========================================
# 5. INFERENCE ENGINE
# ==========================================

if analyze:

    sensor = get_sensor_data()

    if sensor is None:
        st.error(
            "No sensor data available. "
            "Please check Pico WH and FastAPI."
        )

    else:

        # Collect user information
        user = {
            "room_type": room_type,
            "activity": activity,
            "people": int(people),
            "lighting_preference": lighting
        }

        # Run the expert system
        result = evaluate_rules(sensor, user)

        # Save the diagnosis result
        st.session_state.diagnosis_result = result



# ==========================================
# 6. DISPLAY EXPERT SYSTEM DIAGNOSIS
# ==========================================

result = st.session_state.diagnosis_result

if result is not None:

    st.divider()
    st.header("3. Expert System Diagnosis")

    status = result["overall_status"]

    # Display overall room status
    if status == "Critical":
        st.error("Overall Status: CRITICAL")

    elif status == "Warning":
        st.warning("Overall Status: WARNING")

    elif status == "Advisory":
        st.info("Overall Status: ADVISORY")

    else:
        st.success("Overall Status: COMFORTABLE")

    st.write(
        "**Total Triggered Rules:**",
        result["total_rules"]
    )

    # Display the room condition
    st.subheader("Room Conditions")

    if result["triggered_rules"]:

        # Collect unique conclusions
        conclusions = []

        for rule in result["triggered_rules"]:

            conclusion = rule["conclusion"]

            if conclusion not in conclusions:
                conclusions.append(conclusion)

        for conclusion in conclusions:
            st.write("•", conclusion)

    else:
        st.success(
            "No problems detected based on the current rules."
        )

    # Display recommendation
    st.subheader("Recommended Actions")

    if result["triggered_rules"]:

        recommendations = []

        for rule in result["triggered_rules"]:

            recommendation = rule["recommendation"]

            if recommendation not in recommendations:
                recommendations.append(recommendation)

        for index, recommendation in enumerate(
            recommendations, start=1
        ):
            st.write(f"{index}. {recommendation}")

    else:
        st.write(
            "No additional actions are recommended."
        )

    # Display executed rule IDs
    if result["triggered_rules"]:

        rule_ids = [
            rule["rule_id"]
            for rule in result["triggered_rules"]
        ]

        st.caption(
            "Executed Rules: " + ", ".join(rule_ids)
        )

    st.caption(
        "Click Analyze again to update the diagnosis."
    )


    # ==========================================
    # 7. FORWARD CHAINING EXPLANATION
    # ==========================================

    st.header("4. Forward Chaining Explanation")

    with st.expander(
        "View Rule Execution Steps",
        expanded=False
    ):

        if result["reasoning_trace"]:

            for index, step in enumerate(
                result["reasoning_trace"],
                start=1
            ):

                st.write(
                    f"**Step {index}: {step['rule']}**"
                )

                st.write(
                    "**IF:**",
                    " AND ".join(
                        step["required_facts"]
                    )
                )

                st.write(
                    "**THEN:**",
                    step["new_fact"]
                )

                st.divider()

        else:
            st.info(
                "No rules were triggered. "
                "No new facts were generated."
            )

# ==========================================
# 8. FOOTER
# ==========================================

st.divider()

st.caption(
    "Smart Room Comfort & Safety Expert System | "
    "Raspberry Pi Pico WH + FastAPI + Streamlit"
)
