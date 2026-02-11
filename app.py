# import streamlit as st
# import cv2
# import time
# import pandas as pd
# import os
# import numpy as np
# import av
# from textblob import TextBlob
# from streamlit_webrtc import webrtc_streamer, WebRtcMode
# from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
# from reportlab.lib.styles import getSampleStyleSheet
# from reportlab.lib.pagesizes import A4
# from reportlab.lib.units import inch
# import matplotlib.pyplot as plt

# st.set_page_config(page_title="InterviewAI", layout="wide")

# # ---------------- UI STYLE ----------------
# st.markdown("""
# <style>
# .main { background-color: #0e1117; }
# h1, h2, h3 { color: white; }
# .stMetric {
#     background-color: #1c1f26;
#     padding: 15px;
#     border-radius: 10px;
# }
# </style>
# """, unsafe_allow_html=True)

# st.title("🚀 InterviewAI - Smart Interview Coach")
# st.write("AI-powered real-time interview performance analysis")

# # ---------------- EMOTION LOGIC ----------------
# def detect_emotion(sentiment, eye_score):
#     if sentiment > 0.4 and eye_score > 70:
#         return "Highly Confident"
#     elif sentiment > 0.2:
#         return "Confident"
#     elif sentiment < -0.2:
#         return "Nervous"
#     elif eye_score < 40:
#         return "Distracted"
#     else:
#         return "Neutral"

# # ---------------- CAMERA ANALYSIS ----------------
# def analyze_camera():
#     cap = cv2.VideoCapture(0)
#     face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
#     eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

#     start_time = time.time()
#     duration = 5

#     total_frames = 0
#     face_frames = 0
#     eye_frames = 0

#     frame_placeholder = st.empty()

#     while time.time() - start_time < duration:
#         ret, frame = cap.read()
#         if not ret:
#             continue

#         total_frames += 1
#         gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

#         faces = face_cascade.detectMultiScale(gray, 1.3, 5)
#         if len(faces) > 0:
#             face_frames += 1

#         for (x, y, w, h) in faces:
#             roi_gray = gray[y:y+h, x:x+w]
#             eyes = eye_cascade.detectMultiScale(roi_gray)
#             if len(eyes) >= 2:
#                 eye_frames += 1

#         frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#         frame_placeholder.image(frame_rgb, width=350)

#     cap.release()
#     frame_placeholder.empty()

#     face_score = (face_frames / total_frames) * 100 if total_frames else 0
#     eye_score = (eye_frames / total_frames) * 100 if total_frames else 0

#     return round(face_score,2), round(eye_score,2)

# # ---------------- BROWSER AUDIO CAPTURE ----------------
# st.subheader("🎤 Record Your Answer")

# audio_text = st.text_area(
#     "After speaking, paste what you said here (browser mic version).",
#     placeholder="Speak your answer, then type summary here..."
# )

# # ---------------- MAIN BUTTON ----------------
# if st.button("Start Interview Session"):

#     face_score, eye_score = analyze_camera()

#     if audio_text.strip() == "":
#         st.error("Please enter your spoken answer text.")
#         st.stop()

#     sentiment = TextBlob(audio_text).sentiment.polarity
#     word_count = len(audio_text.split())

#     fillers = ["um","uh","like","basically","actually"]
#     filler_count = sum(audio_text.lower().count(word) for word in fillers)

#     emotion = detect_emotion(sentiment, eye_score)

#     confidence_score = (
#         40 +
#         (sentiment * 20) +
#         (word_count * 0.4) -
#         (filler_count * 3) +
#         (eye_score * 0.2)
#     )
#     confidence_score = max(0, min(100, confidence_score))

#     # -------- DISPLAY --------
#     st.subheader("📊 Performance Overview")

#     col1, col2, col3 = st.columns(3)
#     col1.metric("Confidence Score", round(confidence_score,2))
#     col2.metric("Eye Contact %", eye_score)
#     col3.metric("Detected Emotion", emotion)

#     st.progress(int(confidence_score))

#     # -------- FEEDBACK --------
#     st.subheader("🤖 AI Coaching Suggestions")

#     feedback = []

#     if sentiment < 0:
#         feedback.append("Try to maintain a more positive tone.")
#     else:
#         feedback.append("Good positive communication tone.")

#     if filler_count > 3:
#         feedback.append("Reduce filler words like 'um' and 'uh'.")
#     else:
#         feedback.append("Minimal filler words. Good fluency.")

#     if eye_score < 50:
#         feedback.append("Improve eye contact with the camera.")
#     else:
#         feedback.append("Strong eye contact maintained.")

#     if emotion in ["Nervous", "Distracted"]:
#         feedback.append("You appeared slightly nervous. Relax and stay composed.")
#     else:
#         feedback.append("Confident facial behavior detected.")

#     for tip in feedback:
#         st.write("•", tip)

#     # -------- SAVE HISTORY --------
#     data = {"Confidence Score": confidence_score}
#     file = "history.csv"

#     if os.path.exists(file):
#         df = pd.read_csv(file)
#         df = pd.concat([df, pd.DataFrame([data])], ignore_index=True)
#     else:
#         df = pd.DataFrame([data])

#     df.to_csv(file, index=False)

#     # -------- GRAPH --------
#     st.subheader("📈 Performance Trend")
#     fig, ax = plt.subplots()
#     ax.plot(df["Confidence Score"])
#     ax.set_xlabel("Attempt")
#     ax.set_ylabel("Confidence Score")
#     st.pyplot(fig)

#     # -------- PDF --------
#     report_data = {
#         "Emotion": emotion,
#         "Sentiment Score": round(sentiment,2),
#         "Eye Contact %": eye_score,
#         "Filler Words": filler_count,
#         "Word Count": word_count,
#         "Confidence Score": round(confidence_score,2)
#     }

#     pdf_path = "Interview_Report.pdf"
#     doc = SimpleDocTemplate(pdf_path, pagesize=A4)
#     elements = []
#     styles = getSampleStyleSheet()

#     elements.append(Paragraph("<b>Interview Performance Report</b>", styles["Title"]))
#     elements.append(Spacer(1, 0.5 * inch))

#     for key, value in report_data.items():
#         elements.append(Paragraph(f"{key}: {value}", styles["Normal"]))
#         elements.append(Spacer(1, 0.3 * inch))

#     doc.build(elements)

#     with open(pdf_path, "rb") as f:
#         st.download_button("Download Interview Report", f, file_name="Interview_Report.pdf")

import streamlit as st
import cv2
import time
import pandas as pd
import os
import numpy as np
from textblob import TextBlob
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
import matplotlib.pyplot as plt

st.set_page_config(page_title="InterviewAI", layout="wide")

# ---------------- UI STYLE ----------------
st.markdown("""
<style>
.main { background-color: #0e1117; }
h1, h2, h3 { color: white; }
.stMetric {
    background-color: #1c1f26;
    padding: 15px;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

st.title("🚀 InterviewAI - Smart Interview Coach")
st.write("AI-powered real-time interview performance analysis")

# ---------------- SESSION STATE ----------------
if "recording" not in st.session_state:
    st.session_state.recording = False
if "start_time" not in st.session_state:
    st.session_state.start_time = 0
if "face_frames" not in st.session_state:
    st.session_state.face_frames = 0
if "eye_frames" not in st.session_state:
    st.session_state.eye_frames = 0
if "total_frames" not in st.session_state:
    st.session_state.total_frames = 0

# ---------------- EMOTION LOGIC ----------------
def detect_emotion(sentiment, eye_score):
    if sentiment > 0.4 and eye_score > 70:
        return "Highly Confident"
    elif sentiment > 0.2:
        return "Confident"
    elif sentiment < -0.2:
        return "Nervous"
    elif eye_score < 40:
        return "Distracted"
    else:
        return "Neutral"

# ---------------- CAMERA LIVE ANALYSIS ----------------
def analyze_camera_live():
    cap = cv2.VideoCapture(0)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )
    eye_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_eye.xml'
    )

    frame_placeholder = st.empty()
    timer_placeholder = st.empty()

    while st.session_state.recording:
        ret, frame = cap.read()
        if not ret:
            continue

        st.session_state.total_frames += 1

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        if len(faces) > 0:
            st.session_state.face_frames += 1

        for (x, y, w, h) in faces:
            roi_gray = gray[y:y+h, x:x+w]
            eyes = eye_cascade.detectMultiScale(roi_gray)
            if len(eyes) >= 2:
                st.session_state.eye_frames += 1

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_placeholder.image(frame_rgb, width=350)

        elapsed = int(time.time() - st.session_state.start_time)
        timer_placeholder.metric("⏱ Interview Time (sec)", elapsed)

        time.sleep(0.03)

    cap.release()
    frame_placeholder.empty()
    timer_placeholder.empty()

# ---------------- AUDIO TEXT INPUT ----------------
st.subheader("🎤 Paste Your Spoken Answer")
audio_text = st.text_area(
    "After speaking, paste your answer text here:",
    placeholder="Example: Tell me about yourself..."
)

# ---------------- START / STOP BUTTONS ----------------
col1, col2 = st.columns(2)

with col1:
    if st.button("🎬 Start Interview"):
        st.session_state.recording = True
        st.session_state.start_time = time.time()
        st.session_state.face_frames = 0
        st.session_state.eye_frames = 0
        st.session_state.total_frames = 0
        analyze_camera_live()

with col2:
    if st.button("⛔ Stop Interview"):
        st.session_state.recording = False

# ---------------- ANALYSIS AFTER STOP ----------------
if not st.session_state.recording and st.session_state.total_frames > 0:

    face_score = (st.session_state.face_frames / st.session_state.total_frames) * 100
    eye_score = (st.session_state.eye_frames / st.session_state.total_frames) * 100

    face_score = round(face_score, 2)
    eye_score = round(eye_score, 2)

    if audio_text.strip() == "":
        st.warning("Please paste your spoken answer text.")
        st.stop()

    sentiment = TextBlob(audio_text).sentiment.polarity
    word_count = len(audio_text.split())

    fillers = ["um", "uh", "like", "basically", "actually"]
    filler_count = sum(audio_text.lower().count(word) for word in fillers)

    emotion = detect_emotion(sentiment, eye_score)

    confidence_score = (
        40 +
        (sentiment * 20) +
        (word_count * 0.4) -
        (filler_count * 3) +
        (eye_score * 0.2)
    )
    confidence_score = max(0, min(100, confidence_score))

    # ---------------- DISPLAY RESULTS ----------------
    st.subheader("📊 Performance Overview")

    col1, col2, col3 = st.columns(3)
    col1.metric("Confidence Score", round(confidence_score, 2))
    col2.metric("Eye Contact %", eye_score)
    col3.metric("Detected Emotion", emotion)

    st.progress(int(confidence_score))

    # ---------------- AI FEEDBACK ----------------
    st.subheader("🤖 AI Coaching Suggestions")

    feedback = []

    if sentiment < 0:
        feedback.append("Maintain a more positive tone.")
    else:
        feedback.append("Good positive communication tone.")

    if filler_count > 3:
        feedback.append("Reduce filler words like 'um' and 'uh'.")
    else:
        feedback.append("Minimal filler words detected.")

    if eye_score < 50:
        feedback.append("Improve eye contact with the camera.")
    else:
        feedback.append("Strong eye contact maintained.")

    if emotion in ["Nervous", "Distracted"]:
        feedback.append("You appeared slightly nervous. Stay calm and composed.")
    else:
        feedback.append("Confident facial behavior observed.")

    for tip in feedback:
        st.write("•", tip)

    # ---------------- SAVE HISTORY ----------------
    data = {"Confidence Score": confidence_score}
    file = "history.csv"

    if os.path.exists(file):
        df = pd.read_csv(file)
        df = pd.concat([df, pd.DataFrame([data])], ignore_index=True)
    else:
        df = pd.DataFrame([data])

    df.to_csv(file, index=False)

    # ---------------- GRAPH ----------------
    st.subheader("📈 Performance Trend")

    fig, ax = plt.subplots()
    ax.plot(df["Confidence Score"])
    ax.set_xlabel("Attempt")
    ax.set_ylabel("Confidence Score")
    st.pyplot(fig)

    # ---------------- PDF REPORT ----------------
    report_data = {
        "Emotion": emotion,
        "Sentiment Score": round(sentiment, 2),
        "Eye Contact %": eye_score,
        "Filler Words": filler_count,
        "Word Count": word_count,
        "Confidence Score": round(confidence_score, 2)
    }

    pdf_path = "Interview_Report.pdf"
    doc = SimpleDocTemplate(pdf_path, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("<b>Interview Performance Report</b>", styles["Title"]))
    elements.append(Spacer(1, 0.5 * inch))

    for key, value in report_data.items():
        elements.append(Paragraph(f"{key}: {value}", styles["Normal"]))
        elements.append(Spacer(1, 0.3 * inch))

    doc.build(elements)

    with open(pdf_path, "rb") as f:
        st.download_button("Download Interview Report", f, file_name="Interview_Report.pdf")