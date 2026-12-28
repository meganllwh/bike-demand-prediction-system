import os
import requests
import streamlit as st

st.set_page_config(page_title="Bike Sharing AI Assistant")

API_URL = os.getenv(
    "BACKEND_URL",
    "http://127.0.0.1:8000"
)

st.title("AI-Powered Bike Sharing Demand Prediction and Advisory System")

st.write(
    "An AI-powered system for bike-sharing "
    "demand prediction and operational advice."
)

st.divider()

# Check backend connection
try:
    response = requests.get(
        f"{API_URL}/model-info",
        timeout=5
    )
    if response.status_code == 200:
        st.success("Backend connected successfully!")
    else:
        st.warning("Backend is not responding correctly.")
except requests.RequestException:
    st.error("Cannot connect to the FastAPI backend.")

# Select system function
mode = st.selectbox(
    "Select a function",
    [
        "Demand Prediction",
        "Document QnA",
        "AI Agent"
    ]
)


# 1. Demand Prediction
if mode == "Demand Prediction":
    st.subheader("Bike Demand Prediction")
    st.write(
        "Enter the weather and time information to predict the number of bicycle rentals."
    )

    col1, col2 = st.columns(2)

    with col1:
        # Convert readable season names into numerical values
        season_options = {
            "Spring": 1,
            "Summer": 2,
            "Fall": 3,
            "Winter": 4
        }

        season_label = st.selectbox(
            "Season",
            list(season_options.keys())
        )
        season = season_options[season_label]

        # Display month names instead of numbers
        month_options = {
            "January": 1,
            "February": 2,
            "March": 3,
            "April": 4,
            "May": 5,
            "June": 6,
            "July": 7,
            "August": 8,
            "September": 9,
            "October": 10,
            "November": 11,
            "December": 12
        }

        month_label = st.selectbox(
            "Month",
            list(month_options.keys())
        )
        mnth = month_options[month_label]

        # Convert hour into readable time
        hr = st.slider(
            "Hour (24-hour format)",
            0, 23, 10
        )

        # Convert Yes/No into 0/1
        holiday_label = st.selectbox(
            "Holiday",
            ["No", "Yes"]
        )
        holiday = 1 if holiday_label == "Yes" else 0

        # Convert weekday numbers into day names
        weekday_options = {
            "Sunday": 0,
            "Monday": 1,
            "Tuesday": 2,
            "Wednesday": 3,
            "Thursday": 4,
            "Friday": 5,
            "Saturday": 6
        }

        weekday_label = st.selectbox(
            "Weekday",
            list(weekday_options.keys())
        )
        weekday = weekday_options[weekday_label]

    with col2:
        # Convert Yes/No into 0/1
        workingday_label = st.selectbox(
            "Working Day",
            ["No", "Yes"]
        )
        workingday = 1 if workingday_label == "Yes" else 0

        # Display readable weather descriptions
        weather_options = {
            "Clear / Partly Cloudy": 1,
            "Mist / Cloudy": 2,
            "Light Rain/Snow": 3,
            "Heavy Rain/Snow/Fog": 4
        }

        weather_label = st.selectbox(
            "Weather Situation",
            list(weather_options.keys())
        )
        weathersit = weather_options[weather_label]

        temp = st.slider(
            "Temperature (normalized)",
            0.0, 1.0, 0.5
        )

        hum = st.slider(
            "Humidity (normalized)",
            0.0, 1.0, 0.5
        )

        windspeed = st.slider(
            "Windspeed (normalized)",
            0.0, 1.0, 0.2
        )

    if st.button("Predict Demand"):
        input_data = {
            "season": season,
            "mnth": mnth,
            "hr": hr,
            "holiday": holiday,
            "weekday": weekday,
            "workingday": workingday,
            "weathersit": weathersit,
            "temp": temp,
            "hum": hum,
            "windspeed": windspeed
        }

        try:
            response = requests.post(
                f"{API_URL}/predict",
                json=input_data,
                timeout=30
            )
            response.raise_for_status()
            result = response.json()

            st.success(
                f"Predicted Bike Rentals: "
                f"{result['predicted_rentals']}"
            )

        except requests.RequestException as error:
            st.error(f"Prediction failed: {error}")


# 2. Document QnA
elif mode == "Document QnA":
    st.subheader("Bike-sharing Document QnA")
    st.write(
        "Ask questions based on the uploaded bike-sharing planning documents."
    )
    question = st.text_area(
        "Enter your question",
        placeholder="e.g. What factors should operators consider when selecting bike-sharing station locations?"
    )
    if st.button("Ask Question"):
        if question.strip():
            try:
                with st.spinner("Searching documents..."):
                    response = requests.post(
                        f"{API_URL}/ask",
                        json={"question": question},
                        timeout=120
                    )
                    response.raise_for_status()
                    result = response.json()
                st.markdown("### Answer")
                st.write(result["answer"])
                st.markdown("### Sources")
                for source in result["sources"]:
                    st.write(
                        f"- {source['source']} "
                        f"(Page {source['page']})"
                    )
            except requests.HTTPError as error:
                st.error(
                        f"Question answering failed: "
                        f"{error.response.status_code}"
                )
                st.code(error.response.text)
            except requests.RequestException as error:
                st.error(f"Question answering failed: {error}")
        else:
            st.warning("Please enter a question.")

# 3. AI Agent
elif mode == "AI Agent":
    st.subheader("AI Bike-sharing Assistant")
    st.write(
        "Ask the AI agent about bike demand, "
        "predictions or bike-sharing operations."
    )
    if "messages" not in st.session_state:
        st.session_state.messages = []
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    user_input = st.chat_input(
        "Ask the AI agent..."
    )
    if user_input:
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })
        with st.chat_message("user"):
            st.markdown(user_input)
        with st.chat_message("assistant"):
            with st.spinner("AI agent is processing..."):
                try:
                    response = requests.post(
                        f"{API_URL}/agent",
                        json={"message": user_input},
                        timeout=180
                    )
                    response.raise_for_status()
                    result = response.json()
                    answer = result["agent_response"]
                    st.markdown(answer)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })
                except requests.RequestException as error:
                    error_message = (
                        f"Unable to obtain a response: {error}"
                    )
                    st.error(error_message)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_message
                    })
                except requests.HTTPError as error:
                    error_message = (
                        f"Server error: {error.response.status_code}\n\n"
                        f"{error.response.text}"
                    )
                    st.error(error_message)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_message
                    })
                except requests.RequestException as error:
                    error_message = f"Connection error: {error}"
                    st.error(error_message)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_message
                    })