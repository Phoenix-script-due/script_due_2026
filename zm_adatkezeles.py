import os
import sqlite3
from datetime import datetime

MEZOK = ('employee_id', 'full_name', 'username', 'email', 'department', 'role', 'status')
CIMKEK = ('Azonosító', 'Teljes név', 'Felhasználónév', 'E-mail', 'Részleg', 'Szerepkör', 'Állapot')
SZEREPKOROK = ('User', 'System Admin', 'Service Desk')
ALLAPOTOK = ('active', 'inactive')
ADATBAZIS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'users.db')


def zm_idopont():
    return datetime.now().isoformat(timespec='seconds')


def zm_adatellenorzes(adat):
    tiszta = {mezo: adat.get(mezo, '').strip() for mezo in MEZOK}
    tiszta['employee_id'] = tiszta['employee_id'].upper()
    tiszta['username'] = tiszta['username'].casefold()
    tiszta['status'] = tiszta['status'].lower()
    for mezo, cimke in zip(MEZOK, CIMKEK):
        if not tiszta[mezo]:
            raise ValueError(f'Hiányzó mező: {cimke}')
    email = tiszta['email']
    reszek = email.split('@')
    if (len(reszek) != 2 or not reszek[0] or '.' not in reszek[1]
            or any(not resz for resz in reszek[1].split('.'))
            or any(betu.isspace() for betu in email)):
        raise ValueError('Hibás e-mail-formátum')
    if any(betu.isspace() for betu in tiszta['username']):
        raise ValueError('A felhasználónév nem tartalmazhat szóközt')
    if tiszta['role'] not in SZEREPKOROK:
        raise ValueError('Ismeretlen szerepkör! Lehetséges értékek: ' + ', '.join(SZEREPKOROK))
    if tiszta['status'] not in ALLAPOTOK:
        raise ValueError('Ismeretlen állapot (active vagy inactive)')
    return tiszta


def zm_adatbazis_letrehozas(utvonal=ADATBAZIS):
    kapcsolat = sqlite3.connect(utvonal)
    kapcsolat.row_factory = sqlite3.Row
    with kapcsolat:
        kapcsolat.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            employee_id TEXT NOT NULL UNIQUE,
            full_name TEXT NOT NULL,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL,
            department TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('User', 'System Admin', 'Service Desk')),
            status TEXT NOT NULL CHECK(status IN ('active', 'inactive')),
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )''')
    return kapcsolat


def zm_lista(kapcsolat):
    return [dict(sor) for sor in kapcsolat.execute('SELECT * FROM users ORDER BY full_name, employee_id')]


def zm_uj(kapcsolat, adat):
    adat = zm_adatellenorzes(adat)
    ido = zm_idopont()
    kapcsolat.execute('''INSERT INTO users
        (employee_id, full_name, username, email, department, role, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
        tuple(adat[mezo] for mezo in MEZOK) + (ido, ido))


def zm_modositas(kapcsolat, adat):
    adat = zm_adatellenorzes(adat)
    kapcsolat.execute('''UPDATE users SET full_name=?, username=?, email=?, department=?,
        role=?, status=?, updated_at=? WHERE employee_id=?''',
        tuple(adat[mezo] for mezo in MEZOK[1:]) + (zm_idopont(), adat['employee_id']))


def zm_torles(kapcsolat, azonosito):
    kapcsolat.execute('DELETE FROM users WHERE employee_id=?', (azonosito,))
