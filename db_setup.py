import sqlite3

conn = sqlite3.connect('hashitracker.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS log_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    date DATE NOT NULL,
    flare_up TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS symptoms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS logged_symptoms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    log_entry_id INTEGER NOT NULL,
    symptom_id INTEGER NOT NULL,
    severity TEXT NOT NULL,
    FOREIGN KEY (log_entry_id) REFERENCES log_entries(id),
    FOREIGN KEY (symptom_id) REFERENCES symptoms(id)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS lifestyle_factors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    log_entry_id INTEGER NOT NULL,
    inadequate_sleep BOOLEAN,
    poor_sleep_quality BOOLEAN,
    stress TEXT,
    illness BOOLEAN,
    routine_disruption BOOLEAN,
    missed_levothyroxine BOOLEAN,
    missed_hrt BOOLEAN,
    missed_glp1 BOOLEAN,
    missed_calcitriol BOOLEAN,
    missed_mobic BOOLEAN,
    missed_trulance BOOLEAN,
    vaccinations BOOLEAN,
    exercise TEXT,
    FOREIGN KEY (log_entry_id) REFERENCES log_entries(id)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS diet_triggers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS logged_diet_triggers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    log_entry_id INTEGER NOT NULL,
    trigger_id INTEGER NOT NULL,
    FOREIGN KEY (log_entry_id) REFERENCES log_entries(id),
    FOREIGN KEY (trigger_id) REFERENCES diet_triggers(id)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS medications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    type TEXT NOT NULL
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS logged_medications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    log_entry_id INTEGER NOT NULL,
    medication_id INTEGER NOT NULL,
    status TEXT,
    FOREIGN KEY (log_entry_id) REFERENCES log_entries(id),
    FOREIGN KEY (medication_id) REFERENCES medications(id)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS logged_new_medications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    log_entry_id INTEGER NOT NULL,
    name TEXT NOT NULL, 
    FOREIGN KEY (log_entry_id) REFERENCES log_entries(id)
    )
''')

symptom_list = [
    'fatigue', 'facial_flushing', 'brain_fog', 'constipation', 'muscle_aches', 'joint_pain',
    'bone_pain', 'cold_intolerance', 'depression', 'hair_loss', 'dry_skin',
    'puffy_face', 'decreased_sex_drive'
]

for symptom in symptom_list:
    cursor.execute('INSERT OR IGNORE INTO symptoms (name) VALUES (?)', (symptom,))

diet_trigger_list = [
    'gluten', 'soy', 'dairy', 'nightshades', 'grains',
    'nuts_seeds', 'alcohol', 'caffeine', 'added_sugar', 'unknown_exposure'
]

for trigger in diet_trigger_list:
    cursor.execute('INSERT OR IGNORE INTO diet_triggers (name) VALUES (?)', (trigger,))

supplement_list = [
    ('selenium', 'supplement'),
    ('vitamin_d', 'supplement'),
    ('magnesium', 'supplement'),
    ('ldn', 'supplement'),
]

for name, med_type in supplement_list:
    cursor.execute('INSERT OR IGNORE INTO medications (name, type) VALUES (?, ?)', (name, med_type))

conn.commit()
conn.close()
print("Database and all tables created successfully.")