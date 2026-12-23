🎓 StudyZone – Geography Practice Platform

An Interactive Geography MCQ Practice Application Built with Python and Streamlit

StudyZone is a web-based Geography learning and practice platform designed to help students prepare for competitive examinations through topic-wise Multiple Choice Questions (MCQs).

The project transforms Geography study material originally available in PDF format into structured JSON data and uses Python and Streamlit to deliver an interactive learning experience.

Users can explore different Geography topics, select specific subtopics, attempt questions under a time limit, and track their performance through a real-time practice dashboard.

🚀 Key Features

- Topic-wise Learning: Geography questions are organised into main topics and subtopics for systematic preparation.
- Interactive MCQ Practice: Attempt multiple-choice questions through an interactive interface.
- 40-Second Timer: Each question has a 40-second countdown to simulate time-bound examinations.
- Instant Answer Evaluation: Automatically checks submitted answers against the correct answer.
- Performance Tracking: Displays attempted, correct, incorrect and unanswered questions.
- Progress Monitoring: Visual progress bar showing the current position in the practice session.
- Question Source Identification: Displays the associated examination or source of each question when available.
- Modern Dashboard UI: Dark-themed interface with gradient backgrounds, responsive layouts and visually organised cards.
- JSON-Based Question Bank: Stores questions in structured JSON format, making the question database easier to maintain and extend.
- Session Management: Uses Streamlit session state to maintain answers, question progress and practice-session information.

🛠️ Technologies Used

Technology| Purpose
Python| Core application logic
Streamlit| Interactive web application
JSON| Structured question storage
HTML & CSS| Custom dashboard design and styling
Python Collections| Topic and subtopic organisation
Pathlib| File and directory management
Streamlit Session State| Managing user practice sessions
Streamlit Cache| Efficient question loading

📂 Project Structure

StudyZone/
│
├── app.py
│
├── data/
│   └── questions/
│       └── geography.json
│
├── requirements.txt
│
└── README.md

📚 How the Application Works

The application follows a structured data-processing and application-development workflow.

1. PDF to JSON Conversion

Geography study material was initially available in PDF format. The questions were extracted and organised into a structured JSON format to make them easier to process programmatically.

2. Data Organisation

Questions are stored with relevant information, including:

- Main topic
- Subtopic
- Question statement
- Multiple-choice options
- Correct answer
- Examination source (where available)

3. Dynamic Topic Classification

Python's "defaultdict" is used to group questions according to their main topics and subtopics.

This allows users to navigate through the question bank without manually creating separate pages for every topic.

4. Interactive Practice Session

After selecting a subtopic, users can start a practice session. The application displays one question at a time with four answer options and a 40-second timer.

5. Answer Evaluation and Performance Tracking

The application compares the selected option with the correct answer and updates the session statistics accordingly.

It maintains:

- Correct answers
- Incorrect answers
- Unanswered questions
- Total attempted questions

⚙️ Installation and Setup

Follow these steps to run StudyZone locally.

1. Clone the repository

git clone YOUR_REPOSITORY_URL
cd StudyZone

2. Create a virtual environment

python -m venv venv

3. Activate the virtual environment

Windows:

venv\Scripts\activate

Linux / macOS:

source venv/bin/activate

4. Install dependencies

pip install -r requirements.txt

5. Run the application

streamlit run app.py

The application will open in your browser, usually at:

http://localhost:8501

📋 JSON Data Format

The question bank follows a structured JSON format.

Example:

[
  {
    "main_topic": "Physical Geography",
    "subtopic": "Geomorphology",
    "question": "Which layer of the Earth is known as the crust?",
    "options": {
      "A": "Outer solid layer",
      "B": "Inner core",
      "C": "Outer core",
      "D": "Lower mantle"
    },
    "correct_answer": "A",
    "source": "Example Examination"
  }
]

The application reads this JSON file and dynamically generates the topic hierarchy and MCQ practice interface.

🎯 Project Objectives

- Make Geography preparation more interactive and accessible.
- Organise large collections of questions into manageable learning categories.
- Provide a time-bound examination practice environment.
- Track performance during practice sessions.
- Build a scalable question bank using structured data.

🔮 Future Improvements

- User authentication and individual profiles.
- Persistent storage of practice history and scores.
- Randomised question selection.
- Difficulty-based practice modes.
- Detailed explanations for every question.
- Bookmarked questions and revision mode.
- Overall performance analytics.
- Additional subjects such as History, Polity and Economics.

👨‍💻 Author

Ashish Raj

Computer Science and Engineering Student

GitHub: "gitashish19" (https://github.com/gitashish19)

---

StudyZone – Learn with focus. Grow with every question.
