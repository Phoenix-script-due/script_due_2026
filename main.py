import csv
import sqlite3
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from zm_adatkezeles import (MEZOK, CIMKEK, SZEREPKOROK, ALLAPOTOK,
                            zm_adatbazis_letrehozas, zm_lista, zm_uj,
                            zm_modositas, zm_torles)
from zm_csvkezeles import zm_csv_elonezet, zm_csv_importalas, zm_csv_exportalas


class ZMFelhasznaloKezelo:
    def __init__(self, root):
        self.root = root
        self.kapcsolat = zm_adatbazis_letrehozas()
        root.title('IT Felhasználók | Felhasználói nyilvántartás')
        root.geometry('1140x620')
        root.minsize(780, 430)
        root.protocol('WM_DELETE_WINDOW', self.zm_bezaras)
        keret = ttk.Frame(root, padding=15)
        keret.pack(fill='both', expand=True)
        ttk.Label(keret, text='IT Felhasználók', font=('Segoe UI', 22, 'bold')).pack(anchor='w')
        self.osszefoglalo = ttk.Label(keret)
        self.osszefoglalo.pack(anchor='w', pady=(0, 12))
        gombok = ttk.Frame(keret)
        gombok.pack(fill='x', pady=5)
        for felirat, parancs in (
                ('Új felhasználó', self.zm_uj_ablak), ('Módosítás', self.zm_szerkesztes)):
            ttk.Button(gombok, text=felirat, command=parancs).pack(side='left', padx=(0, 5))
        self.allapot_gomb = ttk.Button(gombok, text='Állapotváltás', width=15,
                                       command=self.zm_allapotvaltas, state='disabled')
        self.allapot_gomb.pack(side='left', padx=(0, 5))
        for felirat, parancs in (
                ('Törlés', self.zm_torles_gomb), ('Importálás (csv)', self.zm_import),
                ('Exportálás (csv)', self.zm_export)):
            ttk.Button(gombok, text=felirat, command=parancs).pack(side='left', padx=(0, 5))
        szurok = ttk.Frame(keret)
        szurok.pack(fill='x', pady=8)
        ttk.Label(szurok, text='Keresés:').pack(side='left')
        self.kereses = ttk.Entry(szurok, width=26)
        self.kereses.pack(side='left', padx=5)
        self.kereses.bind('<KeyRelease>', self.zm_frissites)
        ttk.Label(szurok, text='Részleg:').pack(side='left')
        self.reszleg = ttk.Combobox(szurok, state='readonly', width=19)
        self.reszleg.set('Összes')
        self.reszleg.pack(side='left', padx=5)
        self.reszleg.bind('<<ComboboxSelected>>', self.zm_frissites)
        ttk.Label(szurok, text='Állapot:').pack(side='left')
        self.allapot = ttk.Combobox(szurok, state='readonly', width=14,
                                   values=('Összes', 'Aktív', 'Inaktív'))
        self.allapot.set('Összes')
        self.allapot.pack(side='left', padx=5)
        self.allapot.bind('<<ComboboxSelected>>', self.zm_frissites)
        tabla_keret = ttk.Frame(keret)
        tabla_keret.pack(fill='both', expand=True)
        self.tabla = ttk.Treeview(tabla_keret, columns=MEZOK, show='headings', selectmode='browse')
        gorgeto = ttk.Scrollbar(tabla_keret, orient='vertical', command=self.tabla.yview)
        vizszintes = ttk.Scrollbar(tabla_keret, orient='horizontal', command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=gorgeto.set, xscrollcommand=vizszintes.set)
        gorgeto.pack(side='right', fill='y')
        vizszintes.pack(side='bottom', fill='x')
        self.tabla.pack(fill='both', expand=True)
        for mezo, cimke, szelesseg in zip(MEZOK, CIMKEK, (95, 180, 150, 220, 120, 85, 85)):
            self.tabla.heading(mezo, text=cimke)
            self.tabla.column(mezo, width=szelesseg, minwidth=65)
        self.tabla.tag_configure('inactive', foreground='#777777')
        self.tabla.bind('<Double-1>', self.zm_szerkesztes)
        self.tabla.bind('<<TreeviewSelect>>', self.zm_allapot_gomb_frissites)
        self.zm_frissites()

    def zm_frissites(self, event=None):
        kijeloles = self.tabla.selection()
        adatok = zm_lista(self.kapcsolat)
        reszlegek = ['Összes'] + sorted({adat['department'] for adat in adatok})
        self.reszleg.configure(values=reszlegek)
        if self.reszleg.get() not in reszlegek:
            self.reszleg.set('Összes')
        keresett = self.kereses.get().strip().casefold()
        for elem in self.tabla.get_children():
            self.tabla.delete(elem)
        lathato = 0
        aktiv = sum(adat['status'] == 'active' for adat in adatok)
        for adat in adatok:
            statusz = 'Aktív' if adat['status'] == 'active' else 'Inaktív'
            if not any(keresett in adat[mezo].casefold() for mezo in MEZOK[:3]):
                continue
            if self.reszleg.get() not in ('Összes', adat['department']):
                continue
            if self.allapot.get() not in ('Összes', statusz):
                continue
            ertekek = [adat[mezo] for mezo in MEZOK[:-1]] + [statusz]
            self.tabla.insert('', 'end', iid=adat['employee_id'], values=ertekek, tags=(adat['status'],))
            lathato += 1
        self.osszefoglalo.configure(text=f'Összes: {len(adatok)}   |   Aktív: {aktiv}   |   Inaktív: {len(adatok)-aktiv}   |   Találat: {lathato}')

        if kijeloles and self.tabla.exists(kijeloles[0]):
            self.tabla.selection_set(kijeloles[0])
            self.tabla.focus(kijeloles[0])
        self.zm_allapot_gomb_frissites()

    def zm_allapot_gomb_frissites(self, event=None):
        kijeloles = self.tabla.selection()
        if not kijeloles:
            self.allapot_gomb.configure(text='Állapotváltás', state='disabled')
            return
        statusz = self.tabla.set(kijeloles[0], 'status')
        felirat = 'Inaktiválás' if statusz == 'Aktív' else 'Aktiválás'
        self.allapot_gomb.configure(text=felirat, state='normal')

    def zm_kijelolt(self):
        kijeloles = self.tabla.selection()
        if not kijeloles:
            messagebox.showwarning('Kijelölés', 'Válassz ki egy felhasználót!', parent=self.root)
            return None
        return next(adat for adat in zm_lista(self.kapcsolat) if adat['employee_id'] == kijeloles[0])

    def zm_uj_ablak(self):
        self.zm_adatlap()

    def zm_szerkesztes(self, event=None):
        if event is not None and not self.tabla.identify_row(event.y):
            return
        adat = self.zm_kijelolt()
        if adat:
            self.zm_adatlap(adat)

    def zm_adatlap(self, adat=None):
        ablak = tk.Toplevel(self.root)
        ablak.title('Felhasználó módosítása' if adat else 'Új felhasználó')
        ablak.transient(self.root)
        ablak.grab_set()
        keret = ttk.Frame(ablak, padding=16)
        keret.pack(fill='both', expand=True)
        mezok = {}
        for i, (mezo, cimke) in enumerate(zip(MEZOK, CIMKEK)):
            ttk.Label(keret, text=cimke).grid(row=i, column=0, sticky='w', pady=4, padx=(0, 12))
            alap = adat[mezo] if adat else {'role': 'User', 'status': 'active'}.get(mezo, '')
            valtozo = tk.StringVar(value=alap)
            mezok[mezo] = valtozo
            if mezo in ('role', 'status'):
                elem = ttk.Combobox(keret, textvariable=valtozo, state='readonly',
                                     values=SZEREPKOROK if mezo == 'role' else ALLAPOTOK, width=32)
            else:
                elem = ttk.Entry(keret, textvariable=valtozo, width=35)
                if adat and mezo == 'employee_id':
                    elem.configure(state='readonly')
            elem.grid(row=i, column=1, sticky='ew', pady=4)
        def zm_mentes():
            uj_adat = {mezo: valtozo.get() for mezo, valtozo in mezok.items()}
            try:
                with self.kapcsolat:
                    if adat:
                        zm_modositas(self.kapcsolat, uj_adat)
                    else:
                        zm_uj(self.kapcsolat, uj_adat)
            except ValueError as hiba:
                messagebox.showerror('Hibás adat', str(hiba), parent=ablak)
                return
            except sqlite3.IntegrityError:
                messagebox.showerror('Mentési hiba', 'Hiba miatt a mentés nem lehetséges az adatbázisban.', parent=ablak)
                return
            ablak.destroy()
            self.zm_frissites()
        ttk.Button(keret, text='Mentés', command=zm_mentes).grid(row=len(MEZOK), column=1, sticky='e', pady=10)
        ttk.Button(keret, text='Mégse', command=ablak.destroy).grid(row=len(MEZOK), column=0, sticky='w', pady=10)

    def zm_allapotvaltas(self):
        adat = self.zm_kijelolt()
        if not adat:
            return
        if adat['status'] == 'active':
            uj_statusz = 'inactive'
            cim = 'Inaktiválás'
            kerdes = f"Inaktiválod: {adat['full_name']}?"
        else:
            uj_statusz = 'active'
            cim = 'Aktiválás'
            kerdes = f"Aktiválod: {adat['full_name']}?"
        if messagebox.askyesno(cim, kerdes, parent=self.root):
            adat['status'] = uj_statusz
            with self.kapcsolat:
                zm_modositas(self.kapcsolat, adat)
            self.zm_frissites()

    def zm_torles_gomb(self):
        adat = self.zm_kijelolt()
        if adat and messagebox.askyesno('Végleges törlés', f"Végleg törlöd: {adat['full_name']}?", parent=self.root):
            with self.kapcsolat:
                zm_torles(self.kapcsolat, adat['employee_id'])
            self.zm_frissites()

    def zm_import(self):
        utvonal = filedialog.askopenfilename(parent=self.root, filetypes=[('CSV-fájl', '*.csv')])
        if not utvonal:
            return
        try:
            eredmeny = zm_csv_elonezet(utvonal, self.kapcsolat)
        except (OSError, UnicodeError, csv.Error, ValueError) as hiba:
            messagebox.showerror('Importálási hiba', str(hiba), parent=self.root)
            return
        self.zm_import_ablak(eredmeny)

    def zm_import_ablak(self, eredmeny):
        ablak = tk.Toplevel(self.root)
        ablak.title('Importálás | Ellenőrzés és jóváhagyás')
        ablak.geometry('850x420')
        ablak.transient(self.root)
        ablak.grab_set()
        keret = ttk.Frame(ablak, padding=12)
        keret.pack(fill='both', expand=True)
        szamok = {tipus: 0 for tipus in ('Új', 'Frissítés', 'Változatlan', 'Hibás')}
        for sor in eredmeny:
            szamok[sor[2]] += 1
        osszesites = ' | '.join(f'{tipus}: {db}' for tipus, db in szamok.items())
        ttk.Label(keret, text=osszesites).pack(anchor='w', pady=5)
        ttk.Label(keret, text='Csak az új és módosult rekordok kerülnek mentésre.').pack(anchor='w')

        lista_keret = ttk.Frame(keret)
        lista_keret.pack(fill='both', expand=True, pady=8)

        oszlopok = ('sor', 'azonosito', 'muvelet', 'reszlet')
        tabla = ttk.Treeview(lista_keret, columns=oszlopok, show='headings')

        for oszlop, cimke, szelesseg in zip(
                oszlopok,
                ('CSV-sor', 'Azonosító', 'Művelet', 'Részletek'),
                (70, 100, 110, 490)):
            tabla.heading(oszlop, text=cimke)
            tabla.column(oszlop, width=szelesseg)

        tabla.tag_configure('Hibás', foreground='#a52222')
        tabla.tag_configure('Új', foreground='#17652e')
        tabla.tag_configure('Frissítés', foreground='#1f4c99')

        gorgeto = ttk.Scrollbar(lista_keret, orient='vertical', command=tabla.yview)
        tabla.configure(yscrollcommand=gorgeto.set)
        gorgeto.pack(side='right', fill='y')
        tabla.pack(fill='both', expand=True)

        for sor in eredmeny:
            tabla.insert('', 'end', values=sor[:4], tags=(sor[2],))

        def zm_jovahagyas():
            try:
                zm_csv_importalas(self.kapcsolat, eredmeny)
            except (sqlite3.Error, ValueError) as hiba:
                messagebox.showerror('Mentési hiba', f'Nem történt mentés: {hiba}', parent=ablak)
                return
            ablak.destroy()
            self.zm_frissites()
            messagebox.showinfo('Importálás kész', osszesites, parent=self.root)
        ttk.Button(keret, text='Mégse', command=ablak.destroy).pack(side='left')
        gomb = ttk.Button(keret, text='Jóváhagyás', command=zm_jovahagyas)
        gomb.pack(side='right')
        if not szamok['Új'] and not szamok['Frissítés']:
            gomb.state(['disabled'])

    def zm_export(self):
        utvonal = filedialog.asksaveasfilename(parent=self.root, defaultextension='.csv',
                                              filetypes=[('CSV-fájl', '*.csv')])
        if not utvonal:
            return
        try:
            zm_csv_exportalas(utvonal, zm_lista(self.kapcsolat))
        except (OSError, csv.Error) as hiba:
            messagebox.showerror('Exportálási hiba', str(hiba), parent=self.root)
            return
        messagebox.showinfo('Exportálás', 'Az összes felhasználó exportálása sikerült.', parent=self.root)

    def zm_bezaras(self):
        self.kapcsolat.close()
        self.root.destroy()


if __name__ == '__main__':
    root = tk.Tk()
    app = ZMFelhasznaloKezelo(root)
    root.mainloop()
