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