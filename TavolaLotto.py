# -*- coding: utf-8 -*-
import os
from collections import Counter

from kivy.app import App
from kivy.lang import Builder
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout

# ═══════════════════════════════════════════════════════════════════════════
# DATABASE E STRUTTURE STABILI (TAVOLA DI PADRE EMIDIO GORI)
# ═══════════════════════════════════════════════════════════════════════════
BASE_DIR = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
FILE_PATH = os.path.join(BASE_DIR, "archivio_lotto_cappuccino.txt")
RUOTE = ["Bari", "Cagliari", "Firenze", "Genova", "Milano", "Napoli", "Palermo", "Roma", "Torino", "Venezia", "Nazionale"]

MATRICE_EMIDIO = [
    [86, 27, 58, 89, 30, 61,  2, 33, 64,  5, 36, 67,  8, 39, 70, 11, 42, 73],
    [51, 82, 23, 54, 85, 26, 57, 88, 29, 60,  1, 32, 63,  4, 35, 66,  7, 38],
    [16, 47, 78, 19, 50, 81, 22, 53, 84, 25, 56, 87, 28, 59, 90, 31, 62,  3],
    [71, 12, 43, 74, 15, 46, 77, 18, 49, 80, 21, 52, 83, 24, 55, 86, 27, 58],
    [36, 67,  8, 39, 70, 11, 42, 73, 14, 45, 76, 17, 48, 79, 20, 51, 82, 23],
    [ 1, 32, 63,  4, 35, 66,  7, 38, 69, 10, 41, 72, 13, 44, 75, 16, 47, 78],
    [56, 87, 28, 59, 90, 31, 62,  3, 34, 65,  6, 37, 68,  9, 40, 71, 12, 43],
    [21, 52, 83, 24, 55, 86, 27, 58, 89, 30, 61,  2, 33, 64,  5, 36, 67,  8],
    [76, 17, 48, 79, 20, 51, 82, 23, 54, 85, 26, 57, 88, 29, 60,  1, 32, 63],
    [41, 72, 13, 44, 75, 16, 47, 78, 19, 50, 81, 22, 53, 84, 25, 56, 87, 28],
    [ 6, 37, 68,  9, 40, 71, 12, 43, 74, 15, 46, 77, 18, 49, 80, 21, 52, 83],
    [61,  2, 33, 64,  5, 36, 67,  8, 39, 70, 11, 42, 73, 14, 45, 76, 17, 48],
    [26, 57, 88, 29, 60,  1, 32, 63,  4, 35, 66,  7, 38, 69, 10, 41, 72, 13],
    [81, 22, 53, 84, 25, 56, 87, 28, 59, 90, 31, 62,  3, 34, 65,  6, 37, 68],
    [46, 77, 18, 49, 80, 21, 52, 83, 24, 55, 86, 27, 58, 89, 30, 61,  2, 33]
]

# ═══════════════════════════════════════════════════════════════════════════
# INTERFACCIA GRAFICA KV
# ═══════════════════════════════════════════════════════════════════════════
KV = '''
BoxLayout:
    orientation: 'vertical'
    padding: 6
    spacing: 4
    canvas.before:
        Color:
            rgba: 0.03, 0.04, 0.07, 1
        Rectangle:
            pos: self.pos
            size: self.size

    # BARRA RUOTA ATTIVA
    BoxLayout:
        size_hint_y: None
        height: "40dp"
        spacing: 5
        Label:
            text: "🎰 RUOTA ATTIVA:"
            bold: True
            size_hint_x: 0.45
            color: 0.5, 0.75, 1, 1
            font_size: '13sp'
        Spinner:
            id: ruota_spinner
            text: "Bari"
            values: ["Bari", "Cagliari", "Firenze", "Genova", "Milano", "Napoli", "Palermo", "Roma", "Torino", "Venezia", "Nazionale"]
            font_size: '13sp'
            background_color: 0.1, 0.2, 0.4, 1
            on_text: app.cambio_ruota_attiva(self.text)

    # STORICO ESTRAZIONI SALVATE
    ScrollView:
        size_hint_y: 0.16
        canvas.before:
            Color:
                rgba: 0.05, 0.06, 0.1, 1
            Rectangle:
                pos: self.pos
                size: self.size
        GridLayout:
            id: history_layout
            cols: 1
            size_hint_y: None
            height: self.minimum_height
            spacing: 2

    # TABELLONE NUMERICO 1-90
    GridLayout:
        id: grid
        cols: 10
        spacing: 2
        size_hint_y: 0.42

    # PANNELLO PREVISIONI AVANZATO CON VERTIBILI
    BoxLayout:
        orientation: 'vertical'
        size_hint_y: None
        height: "105dp"
        padding: 4
        canvas.before:
            Color:
                rgba: 0.06, 0.14, 0.22, 1
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [6,]
        Label:
            id: info_calc
            text: "Seleziona 5 numeri e clicca su SALVA"
            color: 0.3, 0.8, 0.6, 1
            font_size: '11sp'
        Label:
            id: previsione_ambo_lbl
            text: "AMBO CAPOCORDATA: -- --"
            font_size: '14sp'
            bold: True
            color: 1, 0.75, 0, 1
        Label:
            id: previsione_vertibili_lbl
            text: "RISPETTIVI VERTIBILI: -- --"
            font_size: '14sp'
            bold: True
            color: 0.9, 0.4, 0.9, 1
        Label:
            id: previsione_terno_lbl
            text: "TERNO CAPOCORDATA: -- -- --"
            font_size: '14sp'
            bold: True
            color: 0.2, 0.9, 1, 1

    # UTILITIES ARCHIVIO
    BoxLayout:
        size_hint_y: None
        height: "36dp"
        spacing: 4
        Button:
            text: "💾 SALVA ESTRAZIONE"
            font_size: '11sp'
            bold: True
            background_color: 0.1, 0.45, 0.2, 1
            on_release: app.salva_estrazione_manuale()
        Button:
            text: "📊 STATS"
            font_size: '11sp'
            background_color: 0.15, 0.3, 0.5, 1
            on_release: app.mostra_statistiche()
        Button:
            text: "DEL"
            size_hint_x: 0.22
            font_size: '11sp'
            background_color: 0.6, 0.1, 0.1, 1
            on_release: app.cancella_ultima_estrazione()

    # BOTTONE DI ELABORAZIONE PROFEZIA E BACKTESTING
    Button:
        text: "⛪ PROFEZIA DELLA TAVOLA + VERIFICA ESITI"
        size_hint_y: None
        height: "44dp"
        font_size: '12sp'
        bold: True
        background_color: 0.55, 0.28, 0.08, 1
        on_release: app.calcola_profezia_con_backtest()
'''

# ═══════════════════════════════════════════════════════════════════════════
# MOTORE DI CALCOLO MATEMATICO ED ESTRAZIONE VERTIBILI
# ═══════════════════════════════════════════════════════════════════════════
class MotoreTavolaAutentica:
    def __init__(self):
        self.matrice = MATRICE_EMIDIO
        self.righe = len(self.matrice)
        self.colonne = len(self.matrice[0])

    def trova_coordinate(self, numero):
        for r in range(self.righe):
            for c in range(self.colonne):
                if self.matrice[r][c] == numero:
                    return r, c
        return None

    def calcola_vertibile(self, numero):
        if numero in [9, 90]:
            return 90 if numero == 9 else 9
        if numero in [11, 22, 33, 44, 55, 66, 77, 88]:
            mappa_gemelli = {11:19, 22:29, 33:39, 44:49, 55:59, 66:69, 77:79, 88:89}
            return mappa_gemelli[numero]
        if numero in [19, 29, 39, 49, 59, 69, 79, 89]:
            mappa_inversi = {19:11, 29:22, 39:33, 49:44, 59:55, 69:66, 79:77, 89:88}
            return mappa_inversi[numero]
        
        str_n = f"{numero:02d}"
        if str_n[1] == '0':
            return int(str_n[0])
        if str_n[0] == '0':
            return int(str_n[1] + '0')
            
        return int(str_n[1] + str_n[0])

    def estrai_cinquina_per_singolo_numero(self, numero):
        coord = self.trova_coordinate(numero)
        if not coord:
            return []
        r, c = coord
        
        sopra = self.matrice[(r - 1) % self.righe][c]
        sotto = self.matrice[(r + 1) % self.righe][c]
        sinistra = self.matrice[r][(c - 1) % self.colonne]
        destra = self.matrice[r][(c + 1) % self.colonne]
        
        somma = (sopra + sotto + sinistra + destra) % 90
        if somma == 0: somma = 90
        
        risultato = {sopra, sotto, sinistra, destra, somma}
        
        offset = 1
        while len(risultato) < 5:
            comp = (numero + (offset * 31)) % 90
            if comp == 0: comp = 90
            risultato.add(comp)
            offset += 1
            
        return list(risultato)

    def genera_profezia_da_cinquina(self, cinquina_spia):
        numeri_generati = []
        for num in cinquina_spia:
            numeri_generati.extend(self.estrai_cinquina_per_singolo_numero(num))
            
        frequenze = Counter(numeri_generati)
        top_numeri = [num for num, freq in frequenze.most_common(5)]
        return top_numeri, frequenze

# ═══════════════════════════════════════════════════════════════════════════
# APPLICAZIONE PRINCIPALE
# ═══════════════════════════════════════════════════════════════════════════
class TavolaCappuccinoApp(App):
    def __init__(self):
        super().__init__()
        self.archivio = {r: [] for r in RUOTE}
        self.numeri_selezionati = []
        self.pulsanti_griglia = {}
        self.motore = MotoreTavolaAutentica()

    def build(self):
        self.ui = Builder.load_string(KV)
        
        for i in range(1, 91):
            btn = Button(text=str(i), font_size='11sp', background_normal='', background_color=(0.08, 0.09, 0.12, 1))
            btn.bind(on_release=self.gestisci_selezione_griglia)
            self.ui.ids.grid.add_widget(btn)
            self.pulsanti_griglia[str(i)] = btn
            
        self.carica_archivio_da_file()
        self.cambio_ruota_attiva("Bari")
        return self.ui

    def cambio_ruota_attiva(self, nome_ruota):
        self.numeri_selezionati = []
        self.ripristina_colori_interfaccia()
        self.aggiorna_vista_storico()
        self.ui.ids.info_calc.text = f"Ruota: {nome_ruota} | Estrazioni: {len(self.archivio[nome_ruota])}"
        self.ui.ids.previsione_ambo_lbl.text = "AMBO CAPOCORDATA: -- --"
        self.ui.ids.previsione_vertibili_lbl.text = "RISPETTIVI VERTIBILI: -- --"
        self.ui.ids.previsione_terno_lbl.text = "TERNO CAPOCORDATA: -- -- --"

    def gestisci_selezione_griglia(self, btn):
        num = int(btn.text)
        if num in self.numeri_selezionati:
            self.numeri_selezionati.remove(num)
        elif len(self.numeri_selezionati) < 5:
            self.numeri_selezionati.append(num)
        self.ripristina_colori_interfaccia()

    def ripristina_colori_interfaccia(self):
        for b in self.pulsanti_griglia.values():
            b.background_color = (0.08, 0.09, 0.12, 1)
        for n in self.numeri_selezionati:
            self.pulsanti_griglia[str(n)].background_color = (0.8, 0.45, 0.1, 1)

    def calcola_profezia_con_backtest(self):
        ruota = self.ui.ids.ruota_spinner.text
        estrazioni = self.archivio[ruota]
        
        if not estrazioni or len(estrazioni) == 0:
            self.ui.ids.info_calc.text = f"❌ NESSUN DATO SU {ruota.upper()}!"
            self.ui.ids.previsione_ambo_lbl.text = "AMBO CAPOCORDATA: INSERIRE DATI"
            self.ui.ids.previsione_vertibili_lbl.text = "RISPETTIVI VERTIBILI: INSERIRE DATI"
            self.ui.ids.previsione_terno_lbl.text = "TERNO CAPOCORDATA: INSERIRE DATI"
            self.mostra_popup_errore("ARCHIVIO VUOTO", f"Non ci sono estrazioni per {ruota}.\nSeleziona 5 numeri e premi 'SALVA ESTRAZIONE'.")
            return
            
        ultima_estr = estrazioni[-1]
        top_numeri, frequenze = self.motore.genera_profezia_da_cinquina(ultima_estr)
        
        ambo_puro = top_numeri[:2]
        vertibile_ambo = [self.motore.calcola_vertibile(n) for n in ambo_puro]
        terno_puro = top_numeri[:3]
        
        self.ui.ids.previsione_ambo_lbl.text = f"AMBO CAPOCORDATA: {ambo_puro[0]:02d} - {ambo_puro[1]:02d}"
        self.ui.ids.previsione_vertibili_lbl.text = f"RISPETTIVI VERTIBILI: {vertibile_ambo[0]:02d} - {vertibile_ambo[1]:02d}"
        self.ui.ids.previsione_terno_lbl.text = f"TERNO CAPOCORDATA: {terno_puro[0]:02d} - {terno_puro[1]:02d} - {terno_puro[2]:02d}"
        self.ui.ids.info_calc.text = f"Profezia generata con successo."

        report_esiti = ""
        if len(estrazioni) >= 2:
            report_esiti += "🔎 ANALISI STORICA ESITI (VERIFICA SUI DATI IN MEMORIA):\n"
            report_esiti += "--------------------------------------------------\n"
            
            for idx in range(len(estrazioni) - 1):
                storico_spia = estrazioni[idx]
                successivi_concorsi = estrazioni[idx+1:]
                
                pred_passata, _ = self.motore.genera_profezia_da_cinquina(storico_spia)
                ambo_passato = pred_passata[:2]
                vert_passato = [self.motore.calcola_vertibile(n) for n in ambo_passato]
                quartina_gioco = set(ambo_passato + vert_passato)
                
                report_esiti += f"• Dal Concorso [ {' '.join(f'{x:02d}' for x in storico_spia)} ]\n"
                report_esiti += f"  Quartina calcolata: {sorted(list(quartina_gioco))}\n"
                
                trovato = False
                for colpo, concorso_verifica in enumerate(successivi_concorsi, 1):
                    intersezione = quartina_gioco.intersection(set(concorso_verifica))
                    if len(intersezione) >= 2:
                        report_esiti += f"  🔥 AMBO CENTRATO al colpo {colpo}! Numeri: {list(intersezione)}\n"
                        trovato = True
                        break
                    elif len(intersezione) == 1:
                        report_esiti += f"  🔸... al colpo {colpo} (Estratto: {list(intersezione)[0]})\n"
                        trovato = True
                if not trovato:
                    report_esiti += "  ❌ Nessun esito nei colpi successivi in archivio.\n"
                report_esiti += "\n"
        else:
            report_esiti = "ℹ️ Nota Esiti: Inserisci più estrazioni storiche per la verifica dei colpi passati.\n"

        report = f"⛪ TAVOLA DEL CAPPUCCINO - SISTEMA DI PROFEZIA AVANZATO ⛪\n"
        report += f"Ruota: {ruota.upper()} | Riferimento Ultimo Concorso: {ultima_estr}\n"
        report += "═" * 52 + "\n\n"
        report += f"🔮 PREVISIONE ATTUALE (DA GIOCARE):\n"
        report += f"👉 AMBO SECCO PRINCIPALE: {ambo_puro[0]:02d} - {ambo_puro[1]:02d}\n"
        report += f"👉 AMBO SECCO VERTIBILE:   {vertibile_ambo[0]:02d} - {vertibile_ambo[1]:02d}\n"
        report += f"👉 QUARTINA INTEGRALE: {sorted(list(set(ambo_puro + vertibile_ambo)))}\n"
        report += f"👉 TERNO SECCO CAPOCORDATA: {terno_puro[0]:02d} - {terno_puro[1]:02d} - {terno_puro[2]:02d}\n\n"
        report += "═" * 52 + "\n\n"
        report += report_esiti
        
        self.numeri_selezionati = sorted(list(set(terno_puro + vertibile_ambo)))
        self.ripristina_colori_interfaccia()
        self.visualizza_popup_report("Profezia & Verifica Esiti", report)

    def salva_estrazione_manuale(self):
        ruota = self.ui.ids.ruota_spinner.text
        if len(self.numeri_selezionati) != 5:
            self.mostra_popup_errore("NUMERI INSUFFICIENTI", "Seleziona esattamente 5 numeri sulla griglia!")
            return
        
        nuova = sorted(self.numeri_selezionati)
        if nuova in self.archivio[ruota]:
            stringa_estrazione = ", ".join(map(str, nuova))
            self.mostra_popup_errore(
                "ESTRAZIONE DOPPIA RILEVATA", 
                f"L'estrazione [ {stringa_estrazione} ] esiste già su {ruota}."
            )
            return

        self.archivio[ruota].append(nuova)
        self.scrivi_archivio_su_file()
        self.aggiorna_vista_storico()
        self.numeri_selezionati = []
        self.ripristina_colori_interfaccia()
        self.ui.ids.info_calc.text = f"✅ Concorso salvato correttamente su {ruota}"

    def mostra_popup_errore(self, titolo, messaggio):
        box = BoxLayout(orientation='vertical', padding=12, spacing=10)
        lbl = Label(text=messaggio, font_size="13sp", halign="center", valign="middle", color=(1, 0.3, 0.3, 1))
        lbl.bind(width=lambda instance, value: setattr(instance, 'text_size', (value, None)))
        box.add_widget(lbl)
        btn = Button(text="HO CAPITO, CORREGGO", size_hint_y=None, height="44dp", background_color=(0.7, 0.1, 0.1, 1))
        box.add_widget(btn)
        popup = Popup(title=f"❌ {titolo}", content=box, size_hint=(0.9, 0.45))
        btn.bind(on_release=popup.dismiss)
        popup.open()

    def mostra_statistiche(self):
        ruota = self.ui.ids.ruota_spinner.text
        estrazioni = self.archivio[ruota]
        if not estrazioni:
            self.ui.ids.info_calc.text = "⚠️ Archivio vuoto!"
            return
        tutti_numeri = [n for est in estrazioni for n in est]
        conteggio = Counter(tutti_numeri)
        report = f"📊 STATISTICHE FREQUENZA - RUOTA: {ruota.upper()}\n"
        report += f"Concorsi inseriti: {len(estrazioni)}\n\n"
        for num, freq in conteggio.most_common(5):
            report += f"  • Numero {num:02d} -> Estratto {freq} volte\n"
        self.visualizza_popup_report("Statistiche Ruota", report)

    def cancella_ultima_estrazione(self):
        ruota = self.ui.ids.ruota_spinner.text
        if self.archivio[ruota]:
            self.archivio[ruota].pop()
            self.scrivi_archivio_su_file()
            self.aggiorna_vista_storico()
            self.ui.ids.info_calc.text = "🗑️ Ultimo concorso eliminato."

    def aggiorna_vista_storico(self):
        self.ui.ids.history_layout.clear_widgets()
        ruota = self.ui.ids.ruota_spinner.text
        estrazioni = self.archivio[ruota]
        for i, est in enumerate(reversed(estrazioni)):
            testo = f"Concorso {len(estrazioni)-i:03d} ──> [ " + " ".join(f"{n:02d}" for n in est) + " ]"
            lbl = Label(text=testo, size_hint_y=None, height="24dp", font_size='12sp', color=(0.65, 0.75, 0.85, 1))
            self.ui.ids.history_layout.add_widget(lbl)

    def visualizza_popup_report(self, titolo, testo):
        scroll = ScrollView()
        lbl = Label(text=testo, size_hint_y=None, font_size="12sp", halign="left", valign="top", padding=(10, 10))
        lbl.bind(width=lambda instance, value: setattr(instance, 'text_size', (value, None)))
        lbl.bind(texture_size=lbl.setter('size'))
        scroll.add_widget(lbl)
        box = BoxLayout(orientation='vertical', padding=6, spacing=6)
        box.add_widget(scroll)
        btn = Button(text="CHIUDI REPORT", size_hint_y=None, height="40dp", background_color=(0.12, 0.3, 0.3, 1))
        box.add_widget(btn)
        popup = Popup(title=titolo, content=box, size_hint=(0.95, 0.85))
        btn.bind(on_release=popup.dismiss)
        popup.open()

    def scrivi_archivio_su_file(self):
        with open(FILE_PATH, "w") as f:
            for ruota, estrazioni in self.archivio.items():
                for est in estrazioni:
                    f.write(f"{ruota}|{','.join(map(str, est))}\n")

    def carica_archivio_da_file(self):
        if not os.path.exists(FILE_PATH): return
        with open(FILE_PATH, "r") as f:
            for line in f:
                if "|" in line:
                    ruota, s = line.strip().split("|")
                    if ruota in self.archivio:
                        nums = [int(x) for x in s.split(",") if x.strip().isdigit()]
                        if len(nums) == 5:
                            self.archivio[ruota].append(sorted(nums))

if __name__ == "__main__":
    TavolaCappuccinoApp().run()
