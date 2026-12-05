import os
import streamlit as st
import streamlit.components.v1 as components
from datetime import date
import database as db
import ai_mentor

# Page Config
st.set_page_config(
    page_title="Our Nungcb Dr. Vision Board",
    page_icon="🩺",
    layout="wide",
)


# ==========================================
# SECRET PASSCODE LOCK SCREEN
# ==========================================
def check_passcode():
    if st.session_state.get("authenticated", False):
        return True

    # Reads from .env or Streamlit Secrets (fallback: "futuredr")
    secret_code = os.getenv("APP_PASSCODE")
    if not secret_code:
        try:
            secret_code = st.secrets["APP_PASSCODE"]
        except Exception:
            secret_code = "futuredr"

    st.markdown("""
        <div style="text-align: center; padding: 3rem 1rem 1rem 1rem;">
            <h1 style="color: #4a148c;">🔒 Private Vision Board</h1>
            <p style="color: #5c5470;">Enter your secret passcode to unlock your space ✨</p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.form("passcode_form"):
            entered = st.text_input("Passcode", type="password", placeholder="Enter secret passcode...")
            if st.form_submit_button("Unlock 🩺", use_container_width=True):
                if entered.strip() == secret_code:
                    st.session_state["authenticated"] = True
                    st.rerun()
                else:
                    st.error("Wrong passcode! Try again 💛")
    return False


if not check_passcode():
    st.stop()

# Initialize Database
db.init_db()

# Custom CSS for a warm, personal gift aesthetic
st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(135deg, #fce4ec 0%, #e8eaf6 100%);
        padding: 2rem;
        border-radius: 16px;
        text-align: center;
        margin-bottom: 1.5rem;
        border: 1px solid #f8bbd0;
    }
    .main-header h1 {
        color: #4a148c;
        margin-bottom: 0.3rem;
    }
    .main-header p {
        color: #5c5470;
        font-size: 1.1rem;
    }
    </style>
""", unsafe_allow_html=True)

# Birthday Welcome Banner (Customize with her name!)
st.markdown("""
    <div class="main-header">
        <h1>🩺 A simple present for my Sana's Birthday! ✨</h1>
        <p>Your personal space to dream big, track your MBBS milestones, organize study plans, and stay inspired.</p>
    </div>
""", unsafe_allow_html=True)

# Hidden Birthday Letter
with st.expander("💌 Open Your Birthday Letter", expanded=False):
    st.markdown("""
    ### Happy Birthday! 🎂✨

    I built this little corner of the internet just for you. I know how intense MBBS can get—the endless syllabus, late-night revisions, and clinical postings—so I wanted you to have a space that reminds you of *why* you started and everything you're working toward.

    Pin your biggest dreams, track your wins (big and small), and whenever med school feels heavy, come back here and remember how proud I am of you.

    **Here's to another year of you crushing it, Future Doctor.** 🩺💛
    """)
    if st.button("🎉 Celebrate Again"):
        st.balloons()

# Navigation Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🖼️ Vision Board",
    "🎯 Goal Tracker",
    "📚 Study Plans & Uploads",
    "🤖 AI Study Mentor",
    "⏱️ Study Timer"
])

# ==========================================
# TAB 1: VISION BOARD
# ==========================================
with tab1:
    st.subheader("Your Dream Wall")

    with st.expander("➕ Pin a New Picture to Your Vision Board", expanded=False):
        with st.form("vision_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                v_title = st.text_input("Title / Dream", placeholder="e.g., White Coat Ceremony, Dream Residency")
                v_category = st.selectbox("Category",
                                          ["MBBS & Career", "Travel & Life", "Wellness & Self-Care", "Memories"])
            with col2:
                v_image = st.file_uploader("Upload Picture", type=["png", "jpg", "jpeg", "webp"])
                v_caption = st.text_area("Affirmation or Note", placeholder="Why does this inspire you?", height=80)

            submitted = st.form_submit_button("Pin to Board ✨")
            if submitted:
                if v_title and v_image:
                    db.add_vision_item(v_title, v_caption, v_category, v_image)
                    st.success("Pinned to your vision board!")
                    st.rerun()
                else:
                    st.warning("Please provide both a title and an image.")

    items = db.get_vision_items()
    if not items:
        st.info("Your vision board is waiting for its first dream. Click above to pin a photo!")
    else:
        cols = st.columns(3)
        for idx, item in enumerate(items):
            item_id, title, caption, category, image_path, created_at = item
            with cols[idx % 3]:
                with st.container(border=True):
                    st.image(image_path, use_container_width=True)
                    st.markdown(f"**{title}**")
                    st.caption(f"🏷️ {category} • {created_at}")
                    if caption:
                        st.write(caption)
                    if st.button("Remove", key=f"del_v_{item_id}"):
                        db.delete_vision_item(item_id, image_path)
                        st.rerun()

# ==========================================
# TAB 2: GOAL TRACKER
# ==========================================
with tab2:
    st.subheader("MBBS & Personal Goal Tracker")

    with st.expander("➕ Add a New Goal", expanded=False):
        with st.form("goal_form", clear_on_submit=True):
            g_col1, g_col2, g_col3 = st.columns([3, 2, 2])
            with g_col1:
                g_title = st.text_input("Goal", placeholder="e.g., Finish Pharmacology Cardiovascular unit")
            with g_col2:
                g_category = st.selectbox("Category", [
                    "Subjects & Theory",
                    "Clinical Postings",
                    "Exam Prep (Prof / PG)",
                    "Health & Self-Care",
                    "Personal"
                ])
            with g_col3:
                g_date = st.date_input("Target Date", value=date.today())

            if st.form_submit_button("Add Goal 🎯"):
                if g_title:
                    db.add_goal(g_title, g_category, g_date)
                    st.success("Goal added!")
                    st.rerun()
                else:
                    st.warning("Please enter a goal description.")

    goals = db.get_goals()
    if not goals:
        st.info("No goals added yet. Start by adding a subject target or personal milestone!")
    else:
        completed_count = sum(1 for g in goals if g[5] == 1)
        st.metric("Completed Goals", f"{completed_count} / {len(goals)}")
        st.divider()

        for g in goals:
            g_id, title, category, target_date, progress, completed = g
            with st.container(border=True):
                c1, c2, c3 = st.columns([4, 3, 1])
                with c1:
                    status_icon = "✅" if completed else "📌"
                    st.markdown(f"**{status_icon} {title}**")
                    st.caption(f"Category: {category} | Target: {target_date}")
                with c2:
                    new_progress = st.slider(
                        "Progress %", 0, 100, int(progress),
                        key=f"slider_{g_id}",
                        label_visibility="collapsed"
                    )
                    is_done = new_progress == 100
                    if new_progress != progress:
                        db.update_goal(g_id, new_progress, is_done)
                        st.rerun()
                with c3:
                    if st.button("🗑️", key=f"del_g_{g_id}"):
                        db.delete_goal(g_id)
                        st.rerun()

# ==========================================
# TAB 3: UPLOAD PLANS & SCHEDULES
# ==========================================
with tab3:
    st.subheader("Study Schedules, Timetables & Notes")

    with st.expander("📤 Upload a New Plan", expanded=False):
        with st.form("plan_form", clear_on_submit=True):
            p_title = st.text_input("Plan Name", placeholder="e.g., 2nd Prof Revision Timetable")
            p_notes = st.text_area("Quick Notes", placeholder="Key chapters or deadlines in this file...")
            p_file = st.file_uploader("Upload File (PDF, Image, TXT, DOCX)",
                                      type=["pdf", "png", "jpg", "jpeg", "txt", "docx"])

            if st.form_submit_button("Save Plan 📁"):
                if p_title and p_file:
                    db.add_study_plan(p_title, p_notes, p_file)
                    st.success("Plan uploaded successfully!")
                    st.rerun()
                else:
                    st.warning("Please provide a name and select a file.")

    plans = db.get_study_plans()
    if not plans:
        st.info("Upload your timetables, syllabus PDFs, or revision charts here to keep them in one place.")
    else:
        for p in plans:
            p_id, title, notes, file_path, file_name, uploaded_at = p
            with st.container(border=True):
                col_a, col_b, col_c = st.columns([4, 2, 1])
                with col_a:
                    st.markdown(f"**📄 {title}**")
                    st.caption(f"File: `{file_name}` • Uploaded: {uploaded_at}")
                    if notes:
                        st.write(notes)
                with col_b:
                    st.link_button("⬇️ Open / Download", file_path)
                with col_c:
                    if st.button("🗑️", key=f"del_p_{p_id}"):
                        db.delete_study_plan(p_id, file_path)
                        st.rerun()

# ==========================================
# TAB 4: AI STUDY & LIFE MENTOR
# ==========================================
with tab4:
    st.subheader("AI MBBS Mentor & Advisor")
    st.write("Get personalized study strategies, break down tough goals, or ask for a quick pep talk.")

    active_goals = db.get_goals()

    q_col1, q_col2 = st.columns(2)
    quick_prompt = None

    with q_col1:
        if st.button("✨ Review My Active Goals & Suggest a Weekly Plan", use_container_width=True):
            quick_prompt = "Look at my current active goals and suggest a realistic, burnout-free study plan for this week."
    with q_col2:
        if st.button("💛 Give Me a Med-School Pep Talk", use_container_width=True):
            quick_prompt = "I'm feeling a bit overwhelmed with my MBBS syllabus. Give me a warm, grounding pep talk and one tiny step I can take today."

    user_question = st.text_area(
        "Or ask anything specific:",
        placeholder="e.g., How should I revise Pathology and Pharmacology together before my internals?"
    )

    if st.button("Ask Mentor 🩺", type="primary") or quick_prompt:
        prompt_to_send = quick_prompt if quick_prompt else user_question
        if prompt_to_send.strip():
            with st.spinner("Thinking..."):
                advice = ai_mentor.get_ai_advice(prompt_to_send, active_goals)
            st.markdown("### Mentor's Advice")
            st.markdown(advice)
        else:
            st.warning("Type a question or click one of the quick buttons above.")

# ==========================================
# TAB 5: MBBS POMODORO STUDY TIMER
# ==========================================
with tab5:
    st.subheader("⏱️ Med-School Focus Timer")
    st.write("Pick a study block, put your phone on Do Not Disturb, and lock in.")

    pomodoro_html = """
    <div style="
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        background: linear-gradient(135deg, #fdf2f8 0%, #f3e8ff 100%);
        border: 1px solid #e9d5ff;
        border-radius: 20px;
        padding: 32px 24px;
        text-align: center;
        max-width: 520px;
        margin: 10px auto;
        box-shadow: 0 4px 16px rgba(156, 39, 176, 0.08);
    ">
        <div style="display: flex; justify-content: center; gap: 8px; flex-wrap: wrap; margin-bottom: 20px;">
            <button onclick="setMode(25, 'Classic Pomodoro')" class="mode-btn" id="btn-25">25m Focus</button>
            <button onclick="setMode(50, 'Deep Med Study')" class="mode-btn" id="btn-50">50m Deep Study</button>
            <button onclick="setMode(5, 'Short Break')" class="mode-btn" id="btn-5">5m Break</button>
            <button onclick="setMode(10, 'Long Break')" class="mode-btn" id="btn-10">10m Break</button>
        </div>

        <div id="mode-label" style="font-size: 15px; font-weight: 600; color: #7e22ce; letter-spacing: 0.5px; text-transform: uppercase;">
            Classic Pomodoro
        </div>

        <div id="timer-display" style="font-size: 76px; font-weight: 700; color: #3b0764; margin: 12px 0 24px 0; font-variant-numeric: tabular-nums;">
            25:00
        </div>

        <div style="display: flex; justify-content: center; gap: 12px;">
            <button onclick="startTimer()" style="
                background: #9c27b0; color: white; border: none; padding: 12px 28px;
                border-radius: 12px; font-size: 16px; font-weight: 600; cursor: pointer;
            ">▶ Start</button>
            <button onclick="pauseTimer()" style="
                background: #ffffff; color: #4a148c; border: 1px solid #d8b4fe; padding: 12px 24px;
                border-radius: 12px; font-size: 16px; font-weight: 600; cursor: pointer;
            ">⏸ Pause</button>
            <button onclick="resetTimer()" style="
                background: #ffffff; color: #6b7280; border: 1px solid #e5e7eb; padding: 12px 24px;
                border-radius: 12px; font-size: 16px; font-weight: 600; cursor: pointer;
            ">↺ Reset</button>
        </div>

        <div id="session-count" style="margin-top: 22px; font-size: 14px; color: #6b21a8;">
            Completed sessions today: <strong>0</strong> 🩺
        </div>
    </div>

    <style>
        .mode-btn {
            background: #ffffff;
            color: #581c87;
            border: 1px solid #e9d5ff;
            padding: 8px 14px;
            border-radius: 999px;
            font-size: 13px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
        }
        .mode-btn:hover {
            background: #f3e8ff;
        }
    </style>

    <script>
        let defaultMinutes = 25;
        let timeLeft = defaultMinutes * 60;
        let timerInterval = null;
        let completedSessions = 0;

        function updateDisplay() {
            const mins = Math.floor(timeLeft / 60);
            const secs = timeLeft % 60;
            document.getElementById("timer-display").textContent =
                String(mins).padStart(2, '0') + ":" + String(secs).padStart(2, '0');
        }

        function setMode(minutes, label) {
            pauseTimer();
            defaultMinutes = minutes;
            timeLeft = minutes * 60;
            document.getElementById("mode-label").textContent = label;
            updateDisplay();
        }

        function playChime() {
            try {
                const ctx = new (window.AudioContext || window.webkitAudioContext)();
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = "sine";
                osc.frequency.setValueAtTime(528, ctx.currentTime);
                gain.gain.setValueAtTime(0.2, ctx.currentTime);
                gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 1.2);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start();
                osc.stop(ctx.currentTime + 1.2);
            } catch (e) {}
        }

        function startTimer() {
            if (timerInterval !== null) return;
            timerInterval = setInterval(() => {
                if (timeLeft > 0) {
                    timeLeft--;
                    updateDisplay();
                } else {
                    pauseTimer();
                    playChime();
                    if (defaultMinutes >= 25) {
                        completedSessions++;
                        document.getElementById("session-count").innerHTML =
                            `Completed sessions today: <strong>${completedSessions}</strong> 🩺`;
                    }
                    alert("Time's up! Great job, Future Doctor 🩺✨");
                }
            }, 1000);
        }

        function pauseTimer() {
            if (timerInterval !== null) {
                clearInterval(timerInterval);
                timerInterval = null;
            }
        }

        function resetTimer() {
            pauseTimer();
            timeLeft = defaultMinutes * 60;
            updateDisplay();
        }
    </script>
    """

    components.html(pomodoro_html, height=400)

# One-time birthday balloons when she first unlocks the app
if "celebrated" not in st.session_state:
    st.balloons()
    st.session_state.celebrated = True