import pytest
import sqlite3
import runpy
from pathlib import Path
from app import app



@pytest.fixture
def client(tmp_path, monkeypatch):
    db_setup_path = Path(__file__).parent.parent / 'db_setup.py' # moves up to root folder to obtain, tells what file to get
    monkeypatch.chdir(tmp_path) # moves temporary path for testing
    runpy.run_path(str(db_setup_path)) # runs the obtained file and builds a database in the temp path
    app.config['TESTING'] = True # tells Flask that this is a test so errors are reported clearly
    yield app.test_client() # runs test in a fake browser

def test_home_redirect_logout(client):
    response = client.get('/home')
    assert response.status_code == 302

def test_home_post_creates_log_entry(client):
    conn = sqlite3.connect('hashitracker.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO users (email, username, password_hash) VALUES (?, ?, ?)', ('test@example.com', 'testuser', 'testhash')
    )
    conn.commit()
    conn.close()

    with client.session_transaction() as sess:
        sess['user_id'] = 1

    response = client.post('/home', data={'flare_check': 'on', 'flare_up': '1'})
    assert response.status_code == 302

    conn = sqlite3.connect('hashitracker.db')
    cursor = conn.cursor()
    cursor.execute(
        'SELECT user_id, flare_up FROM log_entries'
    )
    rows = cursor.fetchall()

    conn.close()

    assert rows == [(1, 1)]

def test_home_post_logs_symptoms(client):

    conn = sqlite3.connect('hashitracker.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO users (email, username, password_hash) VALUES (?, ?, ?)', ('test@example.com', 'testuser', 'testhash')
    )

    conn.commit()
    conn.close()

    with client.session_transaction() as sess:
        sess['user_id'] = 1

    response = client.post('/home', data={'fatigue_check': 'on', 'fatigue': '2', 'brain_fog_check': 'on', 'brain_fog': '1'})

    assert response.status_code == 302

    conn = sqlite3.connect('hashitracker.db')
    cursor = conn.cursor()
    cursor.execute(
        'SELECT symptoms.name, logged_symptoms.severity FROM logged_symptoms JOIN symptoms ON logged_symptoms.symptom_id = symptoms.id ORDER BY symptoms.name'
    )

    rows = cursor.fetchall()

    conn.close()

    assert rows == [('brain_fog', 1), ('fatigue', 2)]

def test_lifestyle_factors_and_new_meds(client):

    conn = sqlite3.connect('hashitracker.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO users (email, username, password_hash) VALUES (?, ?, ?)', ('test@example.com', 'testuser', 'testhash')
    )

    conn.commit()
    conn.close()

    with client.session_transaction() as sess:
        sess['user_id'] = 1

    response = client.post('/home', data={'poor_sleep_quality': 'on', 'stress_check': 'on', 'stress': '2', 'new_medication_check': 'on', 'new_medication': 'Tymlos'})

    assert response.status_code == 302

    conn = sqlite3.connect('hashitracker.db')
    cursor = conn.cursor()
    cursor.execute(
        'SELECT poor_sleep_quality, stress, illness FROM lifestyle_factors'
    )

    rows = cursor.fetchall()

    assert rows == [(1, 2, 0)]

    cursor.execute(
        'SELECT name FROM logged_new_medications'
    )

    rows = cursor.fetchall()

    assert rows == [('Tymlos',)]

    conn.close()


def test_home_post_logs_diet_triggers(client):

    conn = sqlite3.connect('hashitracker.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO users (email, username, password_hash) VALUES (?, ?, ?)', ('test@example.com', 'testuser', 'testhash')
    )

    conn.commit()
    conn.close()

    with client.session_transaction() as sess:
        sess['user_id'] = 1

    response = client.post('/home', data={'soy': 'on', 'dairy': 'on', 'gluten': 'on'})

    assert response.status_code == 302

    conn = sqlite3.connect('hashitracker.db')
    cursor = conn.cursor()
    cursor.execute(
        'SELECT diet_triggers.name FROM logged_diet_triggers JOIN diet_triggers ON logged_diet_triggers.trigger_id = diet_triggers.id ORDER BY diet_triggers.name'
    )

    rows = cursor.fetchall()

    assert rows == [('dairy',), ('gluten',), ('soy',)]

    conn.close()

def test_home_post_logs_supplements(client):

    conn = sqlite3.connect('hashitracker.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO users (email, username, password_hash) VALUES (?, ?, ?)', ('test@example.com', 'testuser', 'testhash')
    )

    conn.commit()
    conn.close()

    with client.session_transaction() as sess:
        sess['user_id'] = 1

    response = client.post('/home', data={'selenium': 'on', 'vitamin_d': 'on'})

    assert response.status_code == 302

    conn = sqlite3.connect('hashitracker.db')
    cursor = conn.cursor()
    cursor.execute(
        'SELECT supplements.name FROM logged_supplements JOIN supplements ON logged_supplements.supplement_id = supplements.id ORDER BY supplements.name'
    )

    rows = cursor.fetchall()

    assert rows == [('selenium',), ('vitamin_d',)]

    conn.close()

def test_history_shows_logged_symptom(client):
    
    conn = sqlite3.connect('hashitracker.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO users (email, username, password_hash) VALUES (?, ?, ?)', ('test@example.com', 'testuser', 'testhash')
    )

    conn.commit()
    conn.close()

    with client.session_transaction() as sess:
        sess['user_id'] = 1

    client.post('/home', data={'fatigue_check': 'on', 'fatigue': '2'})

    response = client.post('/history', data={'history-type': 'days-from-current', 'days-from-current': '7'})

    assert response.status_code == 200
    assert 'Fatigue: Moderate' in response.text