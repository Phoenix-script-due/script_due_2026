# IT Felhasználók

## Hallgató
Zilahi Márk

## Leírás

A program vállalati felhasználói adatokat kezel helyi SQLite-adatbázisban. Grafikus felületén új rekord vehető fel, a meglévő rekord módosítható, aktiválható/inaktiválható vagy törölhető. Név, azonosító és felhasználónév alapján kereshető, részleg és állapot alapján szűrhető a lista. Az állapotváltó gomb felirata a kijelölt rekord állapotát követi, tehát ha inaktív felhasználót jelölünk ki, akkor aktiválás lesz, ha aktívat, akkor inaktiválás.

A CSV-import előnézetet készít, pontosabban az azonosító alapján megszámolja az új, módosult, változatlan és hibás rekordokat. Csak a jóváhagyás után menti az új és módosult rekordokat. A forrásfájlból hiányzó felhasználókat nem törli. A CSV-ben ismétlődő azonosítónál csak az első előfordulás vehető figyelembe, így az ismétlődő sor hibás megjelölést kap és nem kerül importálásra. Két különböző felhasználóhoz nem tartozhat azonos felhasználónév. Az e-mail cím formátumát ellenőrizzük, hogy megfelelő-e.

## Indítás

A Python standard könyvtárát használja, illetve a tkinternek elérhetőnek kell lennie. A projekt futtatásához a követelmények szerint a main.py futtatása szükséges.

Az adatbázis első indításkor automatikusan létrejön. A CSV fájlok pontosvesszővel tagoltak és kötött fejléccel rendelkeznek. A program UTF-8 és Windows-1250 kódolású fájlokat képes beolvasni. Az export viszont csakis UTF-8 kódolást használ és az összes rekordot menti.

## Modulok és használt függvények / metódusok

| Modul | Felhasznált elemek | Feladat |
|---|---|---|
| `csv` (bemut) | `register_dialect()`, `reader()`, `writer()`; `writerow()` | CSV-formátum, beolvasás, export |
| `sqlite3` | `connect()`; `execute()`, `close()`, `Row` | adatbázis, SQL-műveletek |
| `os` | `os.path.join()`, `os.path.dirname()`, `os.path.abspath()` | adatbázis elérési útja |
| `datetime` | `datetime.now()`, `isoformat()` | időbélyeg |
| `tkinter` | `Tk()`, `Toplevel()`, `StringVar()`, `mainloop()`, `protocol()`, `bind()`, `grab_set()`, `transient()`, `geometry()`, `title()`, `minsize()`, `destroy()`, `get()` | ablakok, események |
| `tkinter.ttk` | `Frame()`, `Label()`, `Button()`, `Entry()`, `Combobox()`, `Treeview()`, `Scrollbar()`; `pack()`, `grid()`, `configure()`, `get()`, `set()`, `heading()`, `column()`, `tag_configure()`, `insert()`, `delete()`, `get_children()`, `selection()`, `selection_set()`, `exists()`, `focus()`, `identify_row()`, `xview()`, `yview()`, `state()` | grafikus elemek |
| `tkinter.filedialog` | `askopenfilename()`, `asksaveasfilename()` | fájlválasztás |
| `tkinter.messagebox` | `showwarning()`, `showerror()`, `showinfo()`, `askyesno()` | üzenetek és megerősítés |
| `zm_adatkezeles` (saját)  | `zm_idopont()`, `zm_adatellenorzes()`, `zm_adatbazis_letrehozas()`, `zm_lista()`, `zm_uj()`, `zm_modositas()`, `zm_torles()` | ellenőrzés, adatbázis |
| `zm_csvkezeles` (saját)  | `zm_csv_sorok()`, `zm_csv_elonezet()`, `zm_csv_importalas()`, `zm_csv_exportalas()` | import és export |

## Osztály

`ZMFelhasznaloKezelo` (`main.py`): főablak és eseménykezelés. Metódusai: `__init__()`, `zm_frissites()`, `zm_kijelolt()`, `zm_uj_ablak()`, `zm_szerkesztes()`, `zm_adatlap()` (benne `zm_mentes()`), `zm_allapot_gomb_frissites()`, `zm_allapotvaltas()`, `zm_torles_gomb()`, `zm_import()`, `zm_import_ablak()` (benne `zm_jovahagyas()`), `zm_export()`, `zm_bezaras()`.

## Kipróbálás

A programhoz három teszt CSV fájl tartozik, melyek egymás utáni importálása jól demonstrálják a program funkcióinak nagy részét. (Üres adatbázissal érdemes kezdeni, hogy minden funkció látszódjon.)

1. `teszt_osfeltoltes.csv`: öt új felhasználó importálása.
2. Az előző fájl ismételt importálása: mind az öt rekord változatlan.
3. `teszt_adat_update.csv`: egy új felhasználó, három módosult és két változatlan rekord.
4. `teszt_hianyos_adat.csv`: egy új felhasználó és öt hibás rekord.

A tesztek elvégzése után hét felhasználónak kell szerepelnie az adatbázisban. Az előzőeken túl a felületen az új felhasználó hozzáadása, módosítás, törlés, aktiválás és inaktiválás, valamint a keresés, szűrés és CSV-exportálás is kipróbálható.