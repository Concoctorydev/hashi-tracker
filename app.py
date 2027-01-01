from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import re
from dotenv import load_dotenv
import os
from datetime import date, timedelta

app = Flask(__name__)
load_dotenv()
app.secret_key = os.environ.get('SECRET_KEY')


#signup 
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form['email'].lower().strip()
        username = request.form['username'].lower().strip()
        password = request.form['password'].strip()
        repeat_password = request.form['repeat_password'].strip()

        if not email or not username or not password or not repeat_password:
            return render_template('signup.html', error="All fields are required. Please go back and complete all fields.")

        if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
            return render_template('signup.html', error="Please enter a valid email address.")

        if len(password) < 8 or len(password) > 14:
            return render_template('signup.html', error="Password must be between 8 and 14 characters.")

        if not re.search(r'\d', password) or not re.search(r'[A-Za-z]', password):
            return render_template('signup.html', error="Password must contain at least one letter and one number.")

        if password != repeat_password:
            return render_template('signup.html', error="Passwords do not match. Please go back and try again.")

        if not re.match(r'^[\w-]+$', username, re.UNICODE):
            return render_template('signup.html', error="Username can only contain letters, numbers, hyphens, and underscores.")

        password_hash = generate_password_hash(password, method='pbkdf2:sha256')

        conn = sqlite3.connect('hashitracker.db')
        cursor = conn.cursor()

        cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
        if cursor.fetchone():
            conn.close()
            return render_template('signup.html', error="That email is already registered. Please go back and try again.")

        cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
        if cursor.fetchone():
            conn.close()
            return render_template('signup.html', error="That username is already taken. Please go back and try again.")

        cursor.execute(
            'INSERT INTO users (email, username, password_hash) VALUES (?, ?, ?)',
            (email, username, password_hash)
        )
        conn.commit()
        conn.close()

        return render_template('signup_success.html', username=username, email=email)

    return render_template('signup.html')

#login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].lower().strip()
        password = request.form['password'].strip()

        if not username or not password:
            return render_template('login.html', error="Please enter both username and password.")

        conn = sqlite3.connect('hashitracker.db')
        cursor = conn.cursor()
        cursor.execute('SELECT id, password_hash FROM users WHERE username = ?', (username,))
        result = cursor.fetchone()
        conn.close()

        if result is None:
            return render_template('login.html', error="Incorrect username or password")

        user_id, stored_hash = result
        if not check_password_hash(stored_hash, password):
            return render_template('login.html', error="Incorrect username or password")

        session['user_id'] = user_id
        return redirect(url_for('home'))


    return render_template('login.html')


@app.route('/recovery')
def recovery():
    return render_template('recovery.html')


@app.route('/home', methods=['GET', 'POST'])
def home():
    user_id = session.get('user_id')
    
    if user_id is None:
        return redirect(url_for('login'))

    if request.method == 'POST':
        today = date.today().isoformat()
        flare_up = 0
        if 'flare_check' in request.form:
            value = request.form.get('flare_up')
            if value:
                flare_up = int(value)

        inadequate_sleep = 1 if 'inadequate_sleep' in request.form else 0
        poor_sleep_quality = 1 if 'poor_sleep_quality' in request.form else 0 
        illness = 1 if 'illness' in request.form else 0 
        routine_disruption = 1 if 'routine_disruption' in request.form else 0 
        missed_levothyroxine = 1 if 'missed_levothyroxine' in request.form else 0 
        missed_hrt = 1 if 'missed_hrt' in request.form else 0 
        missed_glp1 = 1 if 'missed_glp1' in request.form else 0 
        missed_calcitriol = 1 if 'missed_calcitriol' in request.form else 0 
        missed_mobic = 1 if 'missed_mobic' in request.form else 0 
        missed_trulance = 1 if 'missed_trulance' in request.form else 0 
        vaccinations = 1 if 'vaccinations' in request.form else 0 

        stress = 0
        if 'stress_check' in request.form:
            value = request.form.get('stress')
            if value:
                stress = int(value)

        exercise = 0
        if 'exercise_check' in request.form:
            value = request.form.get('exercise')
            if value:
                exercise = int(value)

        new_medications = []
        if 'new_medication_check' in request.form:
            new_med_text = request.form.get('new_medication', '')
            new_medications = new_med_text.split(',')

        conn = sqlite3.connect('hashitracker.db')
        cursor = conn.cursor()
        cursor.execute('INSERT INTO log_entries (user_id, date, flare_up) VALUES (?, ?, ?)', (user_id, today, flare_up))
        log_entry_id = cursor.lastrowid

        cursor.execute('INSERT INTO lifestyle_factors (log_entry_id, inadequate_sleep, poor_sleep_quality, stress, illness, routine_disruption, missed_levothyroxine, missed_hrt, missed_glp1, missed_calcitriol, missed_mobic, missed_trulance, vaccinations, exercise) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', (log_entry_id, inadequate_sleep, poor_sleep_quality, stress, illness, routine_disruption, missed_levothyroxine, missed_hrt, missed_glp1, missed_calcitriol, missed_mobic, missed_trulance, vaccinations, exercise))

        cursor.execute('SELECT id, name FROM symptoms')
        symptom_rows = cursor.fetchall()

        for symptom_id, symptom_name in symptom_rows:
            if symptom_name + '_check' in request.form:
                severity = request.form.get(symptom_name)

                if severity:
                    cursor.execute('INSERT INTO logged_symptoms (log_entry_id, symptom_id, severity) VALUES (?, ?, ?)', (log_entry_id, symptom_id, int(severity)))

        for med in new_medications:
            med = med.strip()
            if med:
                cursor.execute('INSERT INTO logged_new_medications (log_entry_id, name) VALUES (?, ?)', (log_entry_id, med)) 

        cursor.execute(
            'SELECT id, name FROM diet_triggers'
        )
        diet_triggers_rows = cursor.fetchall()

        for trigger_id, trigger_name in diet_triggers_rows:
            if trigger_name in request.form:
                cursor.execute(
                    'INSERT INTO logged_diet_triggers (log_entry_id, trigger_id) VALUES (?, ?)', (log_entry_id, trigger_id)
                )


        cursor.execute(
            'SELECT id, name FROM supplements'
        )
        supplements_rows = cursor.fetchall()
        
        for supplement_id, supplement_name in supplements_rows:
            if supplement_name in request.form:
                cursor.execute(
                    'INSERT INTO logged_supplements (log_entry_id, supplement_id) VALUES (?, ?)', (log_entry_id, supplement_id)
                )

        conn.commit()
        conn.close()
        return redirect(url_for('home'))


    conn = sqlite3.connect('hashitracker.db')
    cursor = conn.cursor()
    cursor.execute('SELECT username FROM users WHERE id = ?', (user_id,))
    result = cursor.fetchone()
    conn.close()

    username = result[0]
    
    return render_template('home.html', username=username)


@app.route('/trends')
def trends():
    user_id = session.get('user_id')

    if user_id is None:
        return redirect(url_for('login'))

    conn = sqlite3.connect('hashitracker.db')
    cursor = conn.cursor()
    cursor.execute(
        'SELECT COUNT(DISTINCT date) FROM log_entries WHERE user_id = ?', (user_id,)
    )
    days_logged = cursor.fetchone()[0]
    conn.close()

    days_remaining = 5 - days_logged
    trends_unlocked = days_logged >= 5

    return render_template('trends.html', days_logged=days_logged, days_remaining=days_remaining, trends_unlocked=trends_unlocked)

@app.route('/history', methods=['GET', 'POST'])
def history():
    user_id = session.get('user_id')

    if user_id is None:
        return redirect(url_for('login'))

    severity_labels = {1: 'Mild', 2: 'Moderate', 3: 'Severe'}
    exercise_labels = {1: 'Light', 2: 'Moderate', 3: 'Intense'}
    lifestyle_names = ['inadequate_sleep', 'poor_sleep_quality', 'stress', 'illness', 'routine_disruption', 'missed_levothyroxine', 'missed_hrt', 'missed_glp1', 'missed_calcitriol', 'missed_mobic', 'missed_trulance', 'vaccinations', 'exercise']
    entries = []
    searched = False
    history_type = 'days-from-current'
    if request.method == 'POST':
        searched = True
        history_type = request.form.get('history-type')

        if history_type == 'calendar-pick':
            start_date = request.form.get('start-date')
            end_date = request.form.get('end-date')
            if not end_date:
                end_date = start_date
        else:
            days = int(request.form.get('days-from-current'))
            start_date = (date.today() - timedelta(days=days)).isoformat()
            end_date = date.today().isoformat()

        conn = sqlite3.connect('hashitracker.db')
        cursor = conn.cursor()
        cursor.execute(
            'SELECT id, date, flare_up FROM log_entries WHERE user_id = ? AND date >= ? AND date <= ? ORDER BY date DESC, id DESC', (user_id, start_date, end_date)
        )

        rows = cursor.fetchall()

        for entry_id, entry_date, flare_up in rows:
            flare_label = None
            if flare_up:
                flare_label = severity_labels[flare_up]

            cursor.execute(
                'SELECT symptoms.name, logged_symptoms.severity FROM logged_symptoms JOIN symptoms ON logged_symptoms.symptom_id = symptoms.id WHERE logged_symptoms.log_entry_id = ? ORDER BY symptoms.name', (entry_id,)
            )
            symptom_rows = cursor.fetchall()
            symptoms = []
            for symptom_name, severity in symptom_rows:
                symptoms.append({'name': symptom_name.replace('_', ' ').capitalize(), 'severity': severity_labels[severity]})

            cursor.execute(
                'SELECT diet_triggers.name FROM logged_diet_triggers JOIN diet_triggers ON logged_diet_triggers.trigger_id = diet_triggers.id WHERE logged_diet_triggers.log_entry_id = ? ORDER BY diet_triggers.name', (entry_id,)
            )
            trigger_rows = cursor.fetchall()
            diet = []
            for (trigger_name,) in trigger_rows:
                diet.append(trigger_name.replace('_', ' ').capitalize())

            cursor.execute(
                'SELECT supplements.name FROM logged_supplements JOIN supplements ON logged_supplements.supplement_id = supplements.id WHERE logged_supplements.log_entry_id = ? ORDER BY supplements.name', (entry_id,)
            )
            supplement_rows = cursor.fetchall()
            supplements = []
            for supplement_name, in supplement_rows:
                supplements.append(supplement_name.replace('_', ' ').capitalize())
            
            cursor.execute(
                'SELECT name FROM logged_new_medications WHERE logged_new_medications.log_entry_id = ? ORDER BY name', (entry_id,)
            )
            new_med_rows = cursor.fetchall()
            new_meds = []
            for med_name, in new_med_rows:
                new_meds.append(med_name)

            cursor.execute(
                'SELECT inadequate_sleep, poor_sleep_quality, stress, illness, routine_disruption, missed_levothyroxine, missed_hrt, missed_glp1, missed_calcitriol, missed_mobic, missed_trulance, vaccinations, exercise FROM lifestyle_factors WHERE log_entry_id = ?', (entry_id,)
            )
            lifestyle_row = cursor.fetchone()
            lifestyle = []
            for factor_name, value in zip(lifestyle_names, lifestyle_row):
                if value:
                    label = factor_name.replace('_', ' ').capitalize()
                    if factor_name == 'stress':
                        label = label + ': ' + severity_labels[value]
                    elif factor_name == 'exercise':
                        label = label + ': ' + exercise_labels[value]
                    lifestyle.append(label)

            entries.append({'id' : entry_id, 'time' : entry_date, 'symptoms' : symptoms, 'diet': diet, 'supplements': supplements, 'new_medications': new_meds, 'lifestyle': lifestyle, 'flare_up': flare_label})

        conn.close()

    return render_template('history.html', entries=entries, history_type=history_type, searched=searched)

@app.route('/profile')
def profile():
    return render_template('profile.html')

@app.route('/help')
def help():
    return render_template('help.html')

if __name__ == '__main__':
    app.run(debug=True, port=5001)