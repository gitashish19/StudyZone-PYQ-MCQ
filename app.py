import html
import json
import time
from collections import Counter, defaultdict
from pathlib import Path

import streamlit as st

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="StudyZone | Geography Practice",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------- MODERN STUDY DASHBOARD DESIGN ----------------
# Visual direction: clean modern learning/SaaS dashboards, with a deep navy
# background, soft aurora gradients, glass-like cards and clear typography.
st.markdown(
    """
    <style>
    :root {
        --ink: #f4f7ff;
        --muted: #aab8d2;
        --line: rgba(166, 190, 235, .17);
        --panel: rgba(17, 31, 57, .82);
        --accent: #8b9cff;
        --accent-2: #b58cff;
    }

    html, body, [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(ellipse at 12% 8%, rgba(69, 95, 190, .30), transparent 34%),
            radial-gradient(ellipse at 88% 18%, rgba(126, 69, 180, .23), transparent 30%),
            linear-gradient(145deg, #07111f 0%, #0b1830 52%, #11142c 100%) !important;
        color: var(--ink) !important;
    }

    [data-testid="stHeader"] { background: transparent !important; }
    [data-testid="stToolbar"] { right: 1rem; }
    [data-testid="stAppViewContainer"] { min-height: 100vh; }
    .block-container {
        max-width: 1180px;
        padding: 2rem 2rem 4rem 2rem;
    }

    h1, h2, h3, h4, p, label { color: var(--ink); }
    [data-testid="stMarkdownContainer"] p { color: #d8e2f4; }

    .topbar {
        display: flex; align-items: center; justify-content: space-between;
        gap: 12px; margin-bottom: 20px;
    }
    .brand-mark { font-size: 18px; font-weight: 850; letter-spacing: -.4px; color: #fff; }
    .brand-mark span { color: #a9b5ff; }
    .top-pill {
        border: 1px solid var(--line); border-radius: 999px;
        background: rgba(255,255,255,.055); color: #cbd7ef;
        padding: 7px 12px; font-size: 12px; font-weight: 650;
    }

    .hero {
        position: relative; overflow: hidden;
        padding: clamp(28px, 5vw, 54px);
        border: 1px solid rgba(190, 203, 255, .22);
        border-radius: 28px;
        background: linear-gradient(115deg, rgba(42, 65, 132, .94), rgba(74, 55, 133, .91) 55%, rgba(37, 48, 105, .94));
        box-shadow: 0 24px 70px rgba(0,0,0,.28);
        margin: 10px 0 28px 0;
    }
    .hero:after {
        content: ""; position: absolute; width: 300px; height: 300px;
        right: -85px; top: -145px; border-radius: 50%;
        background: rgba(190, 197, 255, .13); filter: blur(2px);
    }
    .eyebrow {
        color: #d6ddff; font-size: 12px; letter-spacing: 2px;
        text-transform: uppercase; font-weight: 800; margin-bottom: 12px;
    }
    .hero h1 {
        color: #fff; font-size: clamp(31px, 5vw, 49px);
        line-height: 1.08; letter-spacing: -1.5px; margin: 0 0 13px 0;
        font-weight: 850;
    }
    .hero p { color: #e0e7ff !important; font-size: 16px; max-width: 650px; margin: 0; }

    .section-heading { font-size: 23px; font-weight: 800; letter-spacing: -.5px; margin: 24px 0 5px; }
    .section-subtitle { color: var(--muted) !important; font-size: 14px; margin-bottom: 18px; }

    .metric-card {
        min-height: 104px; padding: 17px 18px; border-radius: 18px;
        background: linear-gradient(145deg, rgba(24, 43, 75, .94), rgba(17, 30, 55, .94));
        border: 1px solid var(--line); box-shadow: 0 10px 28px rgba(0,0,0,.13);
    }
    .metric-value { font-size: clamp(23px, 3vw, 31px); font-weight: 850; color: #fff; }
    .metric-label { color: #aebed8; font-size: 12px; margin-top: 3px; }

    .topic-card {
        min-height: 116px; padding: 18px; margin: 2px 0 10px;
        border-radius: 18px; border: 1px solid var(--line);
        background: linear-gradient(145deg, rgba(25, 45, 79, .94), rgba(16, 29, 53, .94));
        box-shadow: 0 10px 25px rgba(0,0,0,.13);
    }
    .topic-icon { font-size: 23px; margin-bottom: 9px; }
    .topic-title { color: #f7f9ff; font-size: 15px; font-weight: 800; line-height: 1.35; }
    .topic-meta { color: #aab9d2; font-size: 12px; margin-top: 7px; }

    .crumb {
        display: inline-block; border: 1px solid var(--line);
        border-radius: 999px; background: rgba(255,255,255,.05);
        color: #cbd7f0; padding: 6px 11px; font-size: 12px; margin: 2px 5px 12px 0;
    }
    .question-card {
        padding: clamp(20px, 4vw, 32px); margin: 18px 0;
        border-radius: 22px; border: 1px solid rgba(170,190,240,.2);
        border-left: 4px solid #9a9fff;
        background: linear-gradient(135deg, rgba(26, 45, 78, .97), rgba(24, 34, 68, .97));
        box-shadow: 0 18px 42px rgba(0,0,0,.22);
        color: #f7f9ff; font-size: 20px; font-weight: 650;
        line-height: 1.65; overflow-wrap: anywhere;
    }
    .question-kicker { color: #aebaff; font-size: 11px; font-weight: 850; letter-spacing: 1.8px; margin-bottom: 10px; }
    .source-chip {
        display: inline-block; margin-top: 15px; padding: 5px 10px;
        border-radius: 999px; background: rgba(160,174,255,.12);
        border: 1px solid rgba(160,174,255,.22); color: #d6dcff;
        font-size: 11px; font-weight: 700;
    }

    div[data-testid="stRadio"] > div { gap: 9px; }
    div[data-testid="stRadio"] label {
        background: rgba(25, 43, 72, .92); border: 1px solid rgba(160,180,220,.2);
        border-radius: 14px; padding: 12px 15px; transition: .18s ease;
    }
    div[data-testid="stRadio"] label:hover {
        border-color: #9ba8ff; background: rgba(43, 59, 98, .98);
    }
    div[data-testid="stRadio"] label p {
        color: #f3f6ff !important; font-size: 16px !important; line-height: 1.5 !important;
    }

    .timer-box {
        padding: 12px 10px; text-align: center; border-radius: 14px;
        border: 1px solid rgba(160,174,255,.28);
        background: rgba(31, 43, 79, .92); color: #dfe4ff;
        font-size: 21px; font-weight: 850;
    }
    .feedback-correct, .feedback-wrong, .feedback-left {
        border-radius: 16px; padding: 17px 19px; margin: 14px 0;
        color: #fff; border: 1px solid transparent;
    }
    .feedback-correct { background: rgba(9, 91, 65, .55); border-color: rgba(74,222,128,.65); }
    .feedback-wrong { background: rgba(115, 35, 49, .55); border-color: rgba(248,113,113,.65); }
    .feedback-left { background: rgba(120, 75, 13, .48); border-color: rgba(251,191,36,.65); }
    .feedback-correct h3, .feedback-wrong h3, .feedback-left h3 { color: #fff; margin: 0 0 5px; }

    .stButton > button {
        width: 100%; min-height: 46px; border-radius: 13px;
        border: 1px solid rgba(167,178,255,.48);
        background: linear-gradient(100deg, #5367d9, #7654c8);
        color: #fff; font-weight: 750; font-size: 14px; transition: .18s ease;
    }
    .stButton > button:hover {
        color: #fff; border-color: #d8ddff; transform: translateY(-1px);
        box-shadow: 0 9px 22px rgba(83,103,217,.25);
    }
    .stButton > button:disabled { opacity: .35; }
    [data-testid="stMetric"] {
        background: rgba(25, 43, 72, .82); border: 1px solid var(--line);
        padding: 13px 15px; border-radius: 15px;
    }
    [data-testid="stMetricLabel"] p { color: #aebed8 !important; }
    [data-testid="stMetricValue"] { color: #fff !important; }
    [data-testid="stProgressBar"] > div > div { background: #929cff; }

    @media (max-width: 700px) {
        .block-container { padding: 1rem .85rem 2.5rem; }
        .hero { border-radius: 21px; padding: 27px 21px; }
        .question-card { font-size: 17px; padding: 19px; }
        div[data-testid="stRadio"] label p { font-size: 14px !important; }
        .metric-card { min-height: 86px; padding: 13px 9px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------- LOAD QUESTIONS ----------------
BASE_DIR = Path(__file__).resolve().parent
JSON_FILE = BASE_DIR / "data" / "questions" / "geography.json"


@st.cache_data
def load_questions():
    if not JSON_FILE.exists():
        raise FileNotFoundError(
            f"Question file not found: {JSON_FILE}. Check that data/questions/geography.json exists."
        )
    with open(JSON_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError("geography.json must contain a JSON list of questions.")
    return data


questions = load_questions()
total_questions = len(questions)

# ---------------- TOPIC DATA ----------------
def get_main_topic(question):
    value = question.get("main_topic")
    return value.strip() if isinstance(value, str) and value.strip() else "Uncategorized"


def get_subtopic(question):
    value = question.get("subtopic")
    return value.strip() if isinstance(value, str) and value.strip() else "Uncategorized"


topic_groups = defaultdict(list)
subtopic_groups = defaultdict(list)
for question in questions:
    main_topic = get_main_topic(question)
    subtopic = get_subtopic(question)
    topic_groups[main_topic].append(question)
    subtopic_groups[(main_topic, subtopic)].append(question)

TOPIC_ORDER = [
    "Geography - Meaning and Scope",
    "Physical Geography",
    "Lithosphere",
    "Atmosphere",
    "Hydrosphere",
    "Biosphere",
    "Human and Settlement Geography",
    "Economic Geography",
    "Indian Geography",
    "Miscellaneous",
    "Uncategorized",
]


def ordered_topics():
    present = list(topic_groups.keys())
    ordered = [name for name in TOPIC_ORDER if name in present]
    ordered.extend(sorted(name for name in present if name not in ordered))
    return ordered


TOPIC_ICONS = {
    "Geography - Meaning and Scope": "🧭",
    "Physical Geography": "🌍",
    "Lithosphere": "⛰️",
    "Atmosphere": "☁️",
    "Hydrosphere": "🌊",
    "Biosphere": "🌿",
    "Human and Settlement Geography": "🏙️",
    "Economic Geography": "📈",
    "Indian Geography": "🇮🇳",
    "Miscellaneous": "📚",
    "Uncategorized": "🗂️",
}

# ---------------- SESSION STATE ----------------
DEFAULTS = {
    "page": "home",
    "selected_topic": None,
    "selected_subtopic": None,
    "practice_questions": [],
    "question_index": 0,
    "answers": {},
    "statuses": {},
    "start_times": {},
    "practice_session_id": 0,
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


def start_practice(main_topic, subtopic):
    selected_questions = list(subtopic_groups.get((main_topic, subtopic), []))
    st.session_state.practice_questions = selected_questions
    st.session_state.selected_topic = main_topic
    st.session_state.selected_subtopic = subtopic
    st.session_state.question_index = 0
    st.session_state.answers = {}
    st.session_state.statuses = {}
    st.session_state.start_times = {}
    st.session_state.practice_session_id += 1
    st.session_state.page = "practice"


def go_to(index):
    st.session_state.question_index = index
    st.rerun()


def show_topbar():
    st.markdown(
        """
        <div class="topbar">
            <div class="brand-mark">🎓 Study<span>Zone</span></div>
            <div class="top-pill">GEOGRAPHY • MCQ PRACTICE</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_metric(label, value):
    st.markdown(
        f'<div class="metric-card"><div class="metric-value">{value}</div>'
        f'<div class="metric-label">{html.escape(label)}</div></div>',
        unsafe_allow_html=True,
    )


# ---------------- HOME: MAIN TOPICS ----------------
if st.session_state.page == "home":
    show_topbar()
    st.markdown(
        """
        <section class="hero">
            <div class="eyebrow">YOUR PERSONAL PRACTICE SPACE</div>
            <h1>Learn with focus.<br>Grow with every question.</h1>
            <p>Explore Geography topic by topic, practise previous-year MCQs,
            and understand every answer with instant explanations.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-heading">Your learning dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">Choose a main topic to explore its subtopics.</div>', unsafe_allow_html=True)

    metric_cols = st.columns(3)
    with metric_cols[0]:
        show_metric("TOTAL QUESTIONS", f"{total_questions:,}")
    with metric_cols[1]:
        show_metric("MAIN TOPICS", len(topic_groups))
    with metric_cols[2]:
        show_metric("TIME PER QUESTION", "40 sec")

    st.write("")
    st.markdown('<div class="section-heading">Explore main topics</div>', unsafe_allow_html=True)
    topics = ordered_topics()
    cols = st.columns(3)
    for i, topic in enumerate(topics):
        with cols[i % 3]:
            icon = TOPIC_ICONS.get(topic, "📘")
            count = len(topic_groups[topic])
            st.markdown(
                f'<div class="topic-card"><div class="topic-icon">{icon}</div>'
                f'<div class="topic-title">{html.escape(topic)}</div>'
                f'<div class="topic-meta">{count:,} questions • View subtopics</div></div>',
                unsafe_allow_html=True,
            )
            if st.button(f"Explore {topic} →", key=f"topic_{i}"):
                st.session_state.selected_topic = topic
                st.session_state.page = "subtopics"
                st.rerun()

# ---------------- SUBTOPICS ----------------
elif st.session_state.page == "subtopics":
    show_topbar()
    topic = st.session_state.selected_topic
    if not topic or topic not in topic_groups:
        st.session_state.page = "home"
        st.rerun()

    st.markdown(f'<span class="crumb">Geography</span><span class="crumb">{html.escape(topic)}</span>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-heading">{html.escape(topic)}</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">Select a subtopic to see its practice questions.</div>', unsafe_allow_html=True)

    if st.button("← Back to all main topics", key="back_home"):
        st.session_state.page = "home"
        st.rerun()

    subtopics = sorted(
        {get_subtopic(q) for q in topic_groups[topic]},
        key=lambda value: (value == "Uncategorized", value.lower()),
    )
    cols = st.columns(2)
    for i, subtopic in enumerate(subtopics):
        count = len(subtopic_groups[(topic, subtopic)])
        with cols[i % 2]:
            st.markdown(
                f'<div class="topic-card"><div class="topic-icon">📖</div>'
                f'<div class="topic-title">{html.escape(subtopic)}</div>'
                f'<div class="topic-meta">{count:,} questions available</div></div>',
                unsafe_allow_html=True,
            )
            if st.button(f"Start this subtopic →", key=f"subtopic_{i}"):
                start_practice(topic, subtopic)
                st.rerun()

# ---------------- PRACTICE ----------------
elif st.session_state.page == "practice":
    practice_questions = st.session_state.practice_questions
    session_total = len(practice_questions)

    if session_total == 0:
        st.warning("No questions are available in this subtopic yet.")
        if st.button("Back to subtopics"):
            st.session_state.page = "subtopics"
            st.rerun()
    else:
        @st.fragment(run_every="1s")
        def question_screen():
            index = st.session_state.question_index
            if index >= len(st.session_state.practice_questions):
                st.session_state.question_index = len(st.session_state.practice_questions) - 1
                index = st.session_state.question_index

            active_questions = st.session_state.practice_questions
            active_total = len(active_questions)
            question = active_questions[index]
            status = st.session_state.statuses.get(index)

            if index not in st.session_state.start_times:
                st.session_state.start_times[index] = time.time()

            elapsed = time.time() - st.session_state.start_times[index]
            remaining = max(0, 40 - int(elapsed))
            if remaining == 0 and status is None:
                st.session_state.statuses[index] = "left"
                status = "left"

            correct_count = sum(v == "correct" for v in st.session_state.statuses.values())
            wrong_count = sum(v == "wrong" for v in st.session_state.statuses.values())
            left_count = sum(v == "left" for v in st.session_state.statuses.values())
            attempted = correct_count + wrong_count

            show_topbar()
            st.markdown(
                f'<span class="crumb">{html.escape(st.session_state.selected_topic or "Geography")}</span>'
                f'<span class="crumb">{html.escape(st.session_state.selected_subtopic or "")}</span>',
                unsafe_allow_html=True,
            )
            st.markdown('<div class="section-heading">Practice session</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-subtitle">Choose one answer. Your timer stops as soon as you answer.</div>', unsafe_allow_html=True)

            stat_cols = st.columns(4)
            stat_values = [
                ("Attempted", attempted),
                ("Correct", correct_count),
                ("Incorrect", wrong_count),
                ("Left", left_count),
            ]
            for col, (label, value) in zip(stat_cols, stat_values):
                with col:
                    show_metric(label.upper(), value)

            st.write("")
            progress_col, timer_col = st.columns([4, 1])
            with progress_col:
                st.markdown(f"**Question {index + 1} of {active_total}**")
                st.progress((index + 1) / active_total)
            with timer_col:
                timer_color = "#ff8585" if remaining <= 10 else "#e0e5ff"
                st.markdown(
                    f'<div class="timer-box" style="color:{timer_color}">⏱ {remaining}s</div>',
                    unsafe_allow_html=True,
                )

            question_text = html.escape(str(question.get("question", "Question text unavailable.")))
            source_value = (
                question.get("source")
                or question.get("exam_source")
                or question.get("exam_name")
                or question.get("source_label")
                or "Exam/source not specified"
            )
            source_text = html.escape(str(source_value))
            st.markdown(
                f'<div class="question-card"><div class="question-kicker">QUESTION</div>'
                f'{question_text}<br><span class="source-chip">SOURCE: {source_text}</span></div>',
                unsafe_allow_html=True,
            )
            st.markdown("### Choose your answer")

            options_dict = question.get("options") or {}
            option_keys = list(options_dict.keys())
            correct_key = str(question.get("correct_answer", "")).strip().upper()
            widget_key = f"answer_{st.session_state.practice_session_id}_{index}"
            selected = st.radio(
                "Options",
                options=option_keys,
                format_func=lambda key: f"{str(key).upper()}. {options_dict[key]}",
                index=None,
                key=widget_key,
                disabled=(status is not None),
                label_visibility="collapsed",
            )

            if selected is not None and status is None:
                st.session_state.answers[index] = selected
                if str(selected).strip().upper() == correct_key:
                    st.session_state.statuses[index] = "correct"
                else:
                    st.session_state.statuses[index] = "wrong"
                status = st.session_state.statuses[index]

            if status == "correct":
                st.markdown(
                    '<div class="feedback-correct"><h3>✓ Correct answer!</h3>'
                    '<p>Well done. You selected the right option.</p></div>',
                    unsafe_allow_html=True,
                )
            elif status == "wrong":
                correct_text = html.escape(str(options_dict.get(correct_key, "")))
                st.markdown(
                    f'<div class="feedback-wrong"><h3>✕ Incorrect answer</h3>'
                    f'<p><b>Correct answer:</b> {correct_key}. {correct_text}</p></div>',
                    unsafe_allow_html=True,
                )
            elif status == "left":
                correct_text = html.escape(str(options_dict.get(correct_key, "")))
                st.markdown(
                    f'<div class="feedback-left"><h3>Time is up — question left</h3>'
                    f'<p><b>Correct answer:</b> {correct_key}. {correct_text}</p></div>',
                    unsafe_allow_html=True,
                )

            if status is not None:
                st.markdown("### Explanation")
                st.info(question.get("explanation") or "No explanation available for this question.")

            st.write("")
            previous_col, next_col = st.columns(2)
            with previous_col:
                if st.button("← Previous", disabled=(index == 0), key=f"prev_{st.session_state.practice_session_id}_{index}"):
                    go_to(index - 1)
            with next_col:
                if index < active_total - 1:
                    if st.button("Next question →", key=f"next_{st.session_state.practice_session_id}_{index}"):
                        go_to(index + 1)
                else:
                    if st.button("Finish practice ✓", key=f"finish_{st.session_state.practice_session_id}"):
                        st.session_state.page = "result"
                        st.rerun()

        question_screen()

# ---------------- RESULTS ----------------
elif st.session_state.page == "result":
    active_total = len(st.session_state.practice_questions)
    statuses = st.session_state.statuses
    correct_count = sum(v == "correct" for v in statuses.values())
    wrong_count = sum(v == "wrong" for v in statuses.values())
    left_count = sum(v == "left" for v in statuses.values())
    attempted = correct_count + wrong_count
    pending_count = max(0, active_total - len(statuses))
    accuracy = (correct_count / attempted * 100) if attempted else 0

    show_topbar()
    st.markdown(
        """
        <section class="hero">
            <div class="eyebrow">SESSION SUMMARY</div>
            <h1>Practice completed.</h1>
            <p>Your progress is built one question at a time. Review your result below.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(f"**{html.escape(st.session_state.selected_topic or '')}**  /  **{html.escape(st.session_state.selected_subtopic or '')}**")

    result_cols = st.columns(4)
    for col, (label, value) in zip(
        result_cols,
        [("Attempted", attempted), ("Correct", correct_count), ("Incorrect", wrong_count), ("Left", left_count)],
    ):
        with col:
            show_metric(label.upper(), value)

    st.write("")
    st.metric("Accuracy", f"{accuracy:.1f}%")
    st.caption(f"Questions not yet visited or completed: {pending_count}")
    if accuracy >= 75:
        st.success("Great work — keep building on this progress!")
    else:
        st.info("Keep practising. Review the explanations and try again.")

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("Practice this subtopic again"):
            start_practice(st.session_state.selected_topic, st.session_state.selected_subtopic)
            st.rerun()
    with col_b:
        if st.button("Back to subtopics"):
            st.session_state.page = "subtopics"
            st.rerun()
