from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import os

# =========================
# Flask App Setup
# =========================
app = Flask(__name__)
app.secret_key = "s9dF@2#kL!90xQpZ"


users = {}
quiz_scores = {}
practice_scores = {}

# =========================
# Home
# =========================
@app.route('/')
def home():
    return render_template('home.html')

# =========================
# Signup
# =========================
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if email in users:
            flash("Email already exists!")
            return redirect(url_for('signup'))

        users[email] = password
        session['email'] = email
        return redirect(url_for('dashboard'))

    return render_template('signup.html')

# =========================
# Login
# =========================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if email in users and users[email] == password:
            session['email'] = email
            return redirect(url_for('dashboard'))

        flash("Invalid email or password!")
        return redirect(url_for('login'))

    return render_template('login.html')

# =========================
# Logout
# =========================
@app.route('/logout')
def logout():
    session.pop('email', None)
    return redirect(url_for('home'))

# =========================
# Dashboard
# =========================
@app.route('/dashboard')
def dashboard():
    if 'email' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')

# =========================
# Lessons
# =========================
@app.route('/lessons')
def lessons():
    if 'email' not in session:
        return redirect(url_for('login'))
    return render_template('lessons.html')

# =========================
# Notes
# =========================
@app.route('/notes')
def notes():
    if 'email' not in session:
        return redirect(url_for('login'))
    return render_template('notes.html')

# =========================
# Practice
# =========================
@app.route('/practice', methods=['GET', 'POST'])
def practice():
    if 'email' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        section = request.form['section']
        total = int(request.form['total'])
        correct = int(request.form['correct'])

        email = session['email']
        practice_scores.setdefault(email, {})
        practice_scores[email][section] = f"{correct} / {total}"
        return practice_scores[email][section]

    return render_template('practice.html')

# =========================
# Quiz
# =========================
@app.route('/quiz', methods=['GET', 'POST'])
def quiz():
    if 'email' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        section = request.form['section']
        total = int(request.form['total'])
        correct = int(request.form['correct'])

        email = session['email']
        quiz_scores.setdefault(email, {})
        quiz_scores[email][section] = f"{correct} / {total}"
        return quiz_scores[email][section]

    return render_template('quiz.html')

# =========================
# AI Page
# =========================
@app.route('/ai')
def ai():
    if 'email' not in session:
        return redirect(url_for('login'))
    return render_template('ai.html')

# =========================
# ✅ AI BACKEND (FIXED & WORKING)
# =========================
@app.route('/ask_ai', methods=['POST'])
def ask_ai():
    if 'email' not in session:
        return jsonify({"answer": "Unauthorized"}), 401

    data = request.get_json()
    user_question = data.get("question")

    if not user_question:
        return jsonify({"answer": "Please enter a question."})

    try:
        from openai import OpenAI
        client = OpenAI()  # Uses OPENAI_API_KEY from environment

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful Python programming mentor."},
                {"role": "user", "content": user_question}
            ],
            max_tokens=300
        )

        return jsonify({
            "answer": response.choices[0].message.content
        })

    except Exception as e:
        return jsonify({"answer": f"AI Error: {str(e)}"})

# =========================
# Compiler (Local only)
# =========================
@app.route('/compiler')
def compiler():
    if 'email' not in session:
        return redirect(url_for('login'))

    bat_file_path = os.path.join(os.getcwd(), 'open_python_id.bat')
    if os.path.exists(bat_file_path):
        os.startfile(bat_file_path)

    return redirect(url_for('dashboard'))

# =========================
# Run App
# =========================
if __name__ == '__main__':
    app.run(debug=True)
