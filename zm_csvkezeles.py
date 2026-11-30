import csv

from zm_adatkezeles import MEZOK, CIMKEK, zm_adatellenorzes, zm_lista, zm_uj, zm_modositas

csv.register_dialect('IT Felhasználók', delimiter=';', lineterminator='\r\n', strict=True)


def zm_csv_sorok(utvonal):
    try:
        with open(utvonal, encoding='utf-8-sig', newline='') as fajl:
            return fajl.readlines()
    except UnicodeDecodeError:
        with open(utvonal, encoding='cp1250', newline='') as fajl:
            return fajl.readlines()


def zm_csv_elonezet(utvonal, kapcsolat):
    meglevo_adatok = {adat['employee_id']: adat for adat in zm_lista(kapcsolat)}
    foglalt = {adat['username']: adat['employee_id'] for adat in meglevo_adatok.values()}
    latott = set()
    eredmeny = []
    olvaso = csv.reader(zm_csv_sorok(utvonal), dialect='IT Felhasználók')
    if next(olvaso, None) != list(MEZOK):
        raise ValueError('Hibás vagy hiányzó fejléc. Használd a minta CSV-fájlt!')
    for sor in olvaso:
        if not sor:
            continue
        adat = dict(zip(MEZOK, sor))
        azonosito = adat.get('employee_id', '').strip().upper()
        try:
            if azonosito and azonosito in latott:
                raise ValueError('Ismétlődő azonosító a CSV-ben')
            if azonosito:
                latott.add(azonosito)
            if len(sor) != len(MEZOK):
                raise ValueError('Hibás oszlopszám')
            adat = zm_adatellenorzes(adat)
            if foglalt.get(adat['username'], azonosito) != azonosito:
                raise ValueError('A felhasználónév másik rekordhoz tartozik')
            regi = meglevo_adatok.get(azonosito)
            if regi is None:
                muvelet, reszlet = 'Új', 'Új felhasználó'
            else:
                elteres = []
                for mezo, cimke in zip(MEZOK, CIMKEK):
                    if adat[mezo] != regi[mezo]:
                        elteres.append(cimke)
                muvelet = 'Frissítés' if elteres else 'Változatlan'
                reszlet = ', '.join(elteres) if elteres else 'Nincs eltérés'
            foglalt[adat['username']] = azonosito
        except ValueError as hiba:
            muvelet, reszlet = 'Hibás', str(hiba)
        eredmeny.append((olvaso.line_num, azonosito, muvelet, reszlet, adat))
    return eredmeny


def zm_csv_importalas(kapcsolat, eredmeny):
    with kapcsolat:
        for _, _, muvelet, _, adat in eredmeny:
            if muvelet == 'Új':
                zm_uj(kapcsolat, adat)
            elif muvelet == 'Frissítés':
                zm_modositas(kapcsolat, adat)


def zm_csv_exportalas(utvonal, adatok):
    with open(utvonal, 'w', encoding='utf-8-sig', newline='') as fajl:
        iro = csv.writer(fajl, dialect='IT Felhasználók')
        iro.writerow(MEZOK)
        for adat in adatok:
            iro.writerow([adat[mezo] for mezo in MEZOK])
