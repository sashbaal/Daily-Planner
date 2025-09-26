import streamlit as st
import sqlite3
from datetime import datetime
import random

# -----------------------------
# Session state for refresh
# -----------------------------
if 'refresh' not in st.session_state:
    st.session_state['refresh'] = False

# -----------------------------
# Database setup
# -----------------------------
conn = sqlite3.connect("tasks.db", check_same_thread=False)
c = conn.cursor()
c.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    task TEXT NOT NULL,
    category TEXT,
    done INTEGER DEFAULT 0,
    created_at TEXT
)
""")
conn.commit()

# -----------------------------
# Funny / casual messages
# -----------------------------
add_messages = [
    "Cool, got it saved. Don’t slack now.",
    "Task added… or ignored later, your call.",
    "Another thing on the list. Adulting is hard.",
    "Yup, logged. Pretend you’ll do it.",
]

done_messages = [
    "Nice, you actually did it. Miracles happen.",
    "Task done… celebrate with a snack maybe.",
    "Boom. That’s a checkmark for you.",
    "Another one bites the dust. Kinda proud?",
]

# -----------------------------
# CSS for styling
# -----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Pacifico&display=swap');

/* Background & font */
.stApp {
    background-color: #4B0000; /* darker red, easier on eyes */
    color: #F5F5DC;
    font-family: Helvetica, sans-serif;
}

/* Input boxes */
.stTextInput>div>div>input, .stTextArea>div>div>textarea, .stSelectbox>div>div>select {
    background-color: #A50000; /* deep red */
    color: #F5F5DC;
    border-radius: 12px;
}

/* Title */
.stTitle {
    font-family: 'Pacifico', cursive;
    font-size: 50px;
    color: #F5F5DC;
    text-shadow: 2px 2px 4px #000000;
}

/* Task container */
.task-container {
    background-color: #111111; /* black */
    border-radius: 15px;
    padding: 10px 15px;
    margin-top: 8px;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0px 2px 5px rgba(255,255,255,0.05);
    transition: transform 0.15s;
}

/* Hover effect */
.task-container:hover {
    transform: scale(1.02);
}

/* Done task */
.done {
    text-decoration: line-through;
    color: #AAAAAA;
}

/* Buttons */
button.done-btn {
    background-color: #FFD700 !important;
    color: black !important;
    border-radius: 50%;
    width: 35px;
    height: 35px;
    font-size: 14px;
    padding: 0;
    font-weight: bold;
}

button.delete-btn {
    background-color: #FF3333 !important;
    color: white !important;
    border-radius: 50%;
    width: 35px;
    height: 35px;
    font-size: 14px;
    padding: 0;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# App title
# -----------------------------
st.markdown('<h1 class="stTitle">Daily planner</h1>', unsafe_allow_html=True)

# -----------------------------
# Add new task form
# -----------------------------
with st.form("add_task_form"):
    task_name = st.text_input("What do you wanna do?")
    task_category = st.text_input("Category (optional)")
    submitted = st.form_submit_button("Add it")
    if submitted and task_name.strip() != "":
        c.execute(
            "INSERT INTO tasks (task, category, done, created_at) VALUES (?, ?, ?, ?)",
            (task_name, task_category, 0, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        st.session_state['refresh'] = not st.session_state['refresh']
        st.info(random.choice(add_messages))

# -----------------------------
# Show tasks
# -----------------------------
tasks = c.execute("SELECT * FROM tasks ORDER BY created_at DESC").fetchall()

if tasks:
    for idx, task in enumerate(tasks):
        task_id, task_name, task_category, done, created_at = task
        task_display = f"{task_name} [{task_category}]" if task_category else task_name

        st.markdown('<div class="task-container">', unsafe_allow_html=True)
        cols = st.columns([0.8, 0.1, 0.1])

        # Task text
        if done:
            cols[0].markdown(f"<span class='done'>{task_display}</span>", unsafe_allow_html=True)
        else:
            cols[0].markdown(f"<span>{task_display}</span>", unsafe_allow_html=True)

        # Done button
        if cols[1].button("Yup", key=f"done_{task_id}_{idx}", help="Mark done"):
            c.execute("UPDATE tasks SET done = 1 WHERE id = ?", (task_id,))
            conn.commit()
            st.session_state['refresh'] = not st.session_state['refresh']
            st.info(random.choice(done_messages))

        # Delete button
        if cols[2].button("Bye", key=f"del_{task_id}_{idx}", help="Delete task"):
            c.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()
            st.session_state['refresh'] = not st.session_state['refresh']

        st.markdown('</div>', unsafe_allow_html=True)
