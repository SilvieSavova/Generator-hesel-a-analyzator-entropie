import secrets
import string
import math
import sys
import hashlib
import requests
from datetime import datetime
import customtkinter as ctk
from tkinter import ttk
from CTkMessagebox import CTkMessagebox
 
ctk.set_appearance_mode("dark")
 
 
BG = "#0d1117"       # pozadí okna
KARTA = "#12161d"    # pozadí karet
VYPLN = "#1a1f28"    # pozadí tabulky a logu
OBRYS = "#252b36"    # tenké ohraničení
CERVENA = "#c0392b"  # hlavní akcentová barva
ZELENA = "#5ee07a"
TEXT = "#e6e9ef"
TEXT_SLABY = "#8b93a1"
 
if sys.platform == "darwin":
    FONT = "Menlo"
elif sys.platform.startswith("win"):
    FONT = "Consolas"
else:
    FONT = "DejaVu Sans Mono"
 
 
def font(velikost, tucne=False):
    return ctk.CTkFont(family=FONT, size=velikost, weight="bold" if tucne else "normal")
 
  
def vygeneruj_heslo(delka, znaky):
    heslo = ""
    for i in range(delka):
        heslo += secrets.choice(znaky)
    return heslo
 
 
def vypocitej_entropii(delka, znaky):
    return delka * math.log2(len(znaky))
 
 
def ohodnot_silu(entropie):
    """Vrátí (popisek, název_tagu) podle entropie."""
    if entropie < 40:
        return "Slabé", "slabe"
    elif entropie < 60:
        return "Průměrné", "prumerne"
    elif entropie < 80:
        return "Dobré", "dobre"
    elif entropie < 100:
        return "Silné", "silne"
    else:
        return "Velmi silné", "velmi silne"

def zjisti_znakovou_sadu(heslo):
    """Vrátí řetězec všech znaků ze sad, které heslo používá."""
    ma_mala = False
    ma_velka = False
    ma_cislice = False
    ma_symboly = False
    ma_jine = False

    for znak in heslo:
        if znak in string.ascii_lowercase:
            ma_mala = True
        elif znak in string.ascii_uppercase:
            ma_velka = True
        elif znak in string.digits:
            ma_cislice = True
        elif znak in string.punctuation:
            ma_symboly = True
        else:
            ma_jine = True   # mezera, háčky, čárky...

    sada = ""
    if ma_mala:
        sada += string.ascii_lowercase
    if ma_velka:
        sada += string.ascii_uppercase
    if ma_cislice:
        sada += string.digits
    if ma_symboly:
        sada += string.punctuation
    if ma_jine:
        sada += " ěščřžýáíéúůďťňóĚŠČŘŽÝÁÍÉÚŮĎŤŇÓ"
    return sada

def pocet_uniku(heslo):
    """Vrátí počet výskytů hesla v únicích (0 = nenalezeno), při chybě sítě None."""
    sha1 = hashlib.sha1(heslo.encode("utf-8")).hexdigest().upper()
    prefix, suffix = sha1[:5], sha1[5:]

    try:
        odpoved = requests.get(
            f"https://api.pwnedpasswords.com/range/{prefix}",
            headers={"Add-Padding": "true", "User-Agent": "GeneratorHesel"},
            timeout=10
        )
        odpoved.raise_for_status()
    except requests.RequestException:
        return None

    for radek in odpoved.text.splitlines():
        nalezeny_hash, pocet = radek.split(":")
        if nalezeny_hash == suffix:
            return int(pocet)
    return 0
 
 
# --- Okno ---
app = ctk.CTk(fg_color=BG)
app.title("Generátor hesel")
app.geometry("780x820")
 
cislo_hesla = 1 
 
 
def zapis_log(zprava):
    cas = datetime.now().strftime("%H:%M:%S")
    log.configure(state="normal")
    log.insert("end", f"[{cas}] {zprava}\n")
    log.see("end")
    log.configure(state="disabled")
 
 
# --- Hlavička ---
hlavicka = ctk.CTkFrame(app, fg_color="transparent")
hlavicka.pack(fill="x", padx=25, pady=(20, 5))
 
ctk.CTkLabel(hlavicka, text="🛡", font=font(34), text_color=TEXT).pack(side="left", padx=(0, 10))
nazev = ctk.CTkFrame(hlavicka, fg_color="transparent")
nazev.pack(side="left")
ctk.CTkLabel(nazev, text="GENERÁTOR HESEL A ANALÝZA ENTROPIE", font=font(22, True), text_color=TEXT).pack(anchor="w")
 
# --- Nastavení (karta) ---
nastaveni = ctk.CTkFrame(app, fg_color=KARTA, border_color=OBRYS, border_width=1, corner_radius=14)
nastaveni.pack(fill="x", padx=20, pady=(10, 10))
 
ctk.CTkLabel(nastaveni, text="Délka hesla", font=font(14), text_color=TEXT).grid(row=0, column=0, padx=20, pady=(18, 10), sticky="w")
delka_label = ctk.CTkLabel(nastaveni, text="12", width=30, font=font(14, True), text_color=TEXT)
delka_label.grid(row=0, column=2, padx=(10, 20), pady=(18, 10))
 
 
def zmena_delky(hodnota):
    delka_label.configure(text=str(int(hodnota)))
 
 
slider = ctk.CTkSlider(nastaveni, from_=12, to=64, number_of_steps=52, command=zmena_delky, progress_color=CERVENA, button_color=CERVENA, button_hover_color="#e04a3a")
slider.set(12)
slider.grid(row=0, column=1, padx=10, pady=(18, 10), sticky="ew")
nastaveni.columnconfigure(1, weight=1)
 
ctk.CTkLabel(nastaveni, text="Počet hesel", font=font(14), text_color=TEXT).grid(row=1, column=0, padx=20, pady=10, sticky="w")
pocet_entry = ctk.CTkEntry(nastaveni, width=80, font=font(14), fg_color=VYPLN, border_color=OBRYS, text_color=TEXT)
pocet_entry.insert(0, "5")
pocet_entry.grid(row=1, column=1, padx=10, sticky="w")
 
# přepínače ve dvou sloupcích
prepinace = ctk.CTkFrame(nastaveni, fg_color="transparent")
prepinace.grid(row=2, column=0, columnspan=3, sticky="ew", padx=20, pady=(5, 15))
prepinace.columnconfigure((0, 1), weight=1)

def vzhled_prepinace(p):
    if p.get():
        p.configure(button_color=ZELENA, button_hover_color="#7af092", border_color="#2f8f4a")
    else:
        p.configure(button_color=TEXT, button_hover_color="#ffffff", border_color="transparent")
 
 
def novy_prepinac(text, radek):
    ctk.CTkLabel(prepinace, text=text, font=font(14), text_color=TEXT).grid(row=radek, column=0, sticky="w", pady=7)
    p = ctk.CTkSwitch(prepinace, text="", width=50, switch_width=48, switch_height=24, fg_color=OBRYS, progress_color="#1c4a2a")
    p.configure(command=lambda: vzhled_prepinace(p))
    p.select()
    vzhled_prepinace(p)
    p.grid(row=radek, column=1, sticky="e", pady=7)
    return p
 
 
velka = novy_prepinac("Velká písmena", 0)
cisla = novy_prepinac("Číslice", 1)
symboly = novy_prepinac("Speciální znaky", 2)

def analyzuj_heslo():
    heslo = vlastni_entry.get()
    if not heslo:
        CTkMessagebox(title="Upozornění", message="Nejdřív zadejte heslo, které chcete analyzovat.",
                      icon="warning", master=app)
        return

    sada = zjisti_znakovou_sadu(heslo)
    H = vypocitej_entropii(len(heslo), sada)
    popisek, _ = ohodnot_silu(H)
    pocet = pocet_uniku(heslo)

    zprava = f"Délka: {len(heslo)} znaků\nEntropie: {H:.1f} bitů ({popisek})\n\n"
    if pocet is None:
        zprava += "Kontrola úniku se nepodařila (chyba připojení)."
        ikona = "warning"
        vysledek = "chyba připojení"
    elif pocet > 0:
        zprava += (f"POZOR: heslo se objevilo v únicích {pocet}×.\n"
                   "Nepoužívejte ho, bez ohledu na entropii.")
        ikona = "cancel"
        vysledek = f"nalezeno v únicích ({pocet}×)"
    else:
        zprava += "Heslo nebylo nalezeno v databázi známých úniků."
        ikona = "check"
        vysledek = "nenalezeno v únicích"

    CTkMessagebox(title="Analýza hesla", message=zprava, icon=ikona, master=app)
    zapis_log(f"Analýza vlastního hesla: {len(heslo)} znaků, {H:.1f} bitů, {vysledek}")

vlastni = ctk.CTkFrame(app, fg_color=KARTA, border_color=OBRYS, border_width=1, corner_radius=14)
vlastni.pack(fill="x", padx=20, pady=(0, 10))

ctk.CTkLabel(vlastni, text="Vlastní heslo", font=font(14), text_color=TEXT).pack(side="left", padx=20, pady=15)

vlastni_entry = ctk.CTkEntry(vlastni, show="•", font=font(14), fg_color=VYPLN,
                             border_color=OBRYS, text_color=TEXT,
                             placeholder_text="Zadejte heslo k analýze")
vlastni_entry.pack(side="left", fill="x", expand=True, padx=(0, 10), pady=15)

ctk.CTkButton(vlastni, text="Analyzovat", command=analyzuj_heslo, font=font(13),
              height=36, corner_radius=8, fg_color="#5c1d17", hover_color="#7a2820",
              border_color="#e04a3a", border_width=1).pack(side="right", padx=(0, 20), pady=15)
 
 
# --- Tabulka ---
styl = ttk.Style()
styl.theme_use("clam")
styl.configure("Treeview", background=VYPLN, foreground=TEXT, fieldbackground=VYPLN, rowheight=30, borderwidth=0, font=(FONT, 12))
styl.configure("Treeview.Heading", background=KARTA, foreground=TEXT_SLABY, font=(FONT, 11, "bold"), borderwidth=0, relief="flat")
styl.map("Treeview", background=[("selected", CERVENA)], foreground=[("selected", "white")])
styl.map("Treeview.Heading", background=[("active", OBRYS)])
 
tabulka = ttk.Treeview(app, columns=("c", "heslo", "entropie", "sila"), show="headings", height=10, selectmode="browse")
tabulka.heading("c", text="#")
tabulka.heading("heslo", text="Heslo")
tabulka.heading("entropie", text="Entropie")
tabulka.heading("sila", text="Síla")
tabulka.column("c", width=45, anchor="center")
tabulka.column("heslo", width=340)
tabulka.column("entropie", width=100, anchor="center")
tabulka.column("sila", width=150, anchor="center")
tabulka.pack(fill="both", expand=True, padx=20, pady=10)
 
# barvy textu podle síly
tabulka.tag_configure("slabe", foreground="#e5534b")
tabulka.tag_configure("prumerne", foreground="#e58f4b")
tabulka.tag_configure("dobre", foreground="#e5c84b")
tabulka.tag_configure("silne", foreground="#9be05e")
tabulka.tag_configure("velmi silne", foreground=ZELENA)
tabulka.tag_configure("stare", foreground="#5b6270")
 
# --- Log ---
log = ctk.CTkTextbox(app, height=110, state="disabled", font=font(12), fg_color=VYPLN, border_color=OBRYS, border_width=1, text_color=TEXT_SLABY)
log.pack(fill="x", padx=20, pady=(0, 10))
 
 
# --- AKCE TLAČÍTEK ---
 
def generuj():
    global cislo_hesla
 
    # kontrola počtu hesel
    try:
        pocet = int(pocet_entry.get())
        if pocet < 1 or pocet > 100:
            raise ValueError
    except ValueError:
        CTkMessagebox(title="Chyba", message="Počet hesel musí být celé číslo v rozsahu 1-100.", icon="cancel", master=app)

        def vrat_fokus():
            app.lift()
            pocet_entry.focus_force()
            pocet_entry.select_range(0, "end")

        app.after(100, vrat_fokus)
        return
 
    znaky = string.ascii_lowercase
    if velka.get():
        znaky += string.ascii_uppercase
    if cisla.get():
        znaky += string.digits
    if symboly.get():
        znaky += string.punctuation
 
    delka = int(slider.get())
    H = vypocitej_entropii(delka, znaky)
    popisek, tag = ohodnot_silu(H)

    for radek in tabulka.get_children():
        tabulka.item(radek, tags=("stare",))
 
    for _ in range(pocet):
        heslo = vygeneruj_heslo(delka, znaky)
        tabulka.insert("", "end", values=(cislo_hesla, heslo, f"{H:.1f} b", popisek), tags=(tag,))
        cislo_hesla += 1
 
    # sjede dolů na nejnovější heslo
    posledni = tabulka.get_children()[-1]
    tabulka.see(posledni)
 
    zapis_log(f"Vygenerováno {pocet} hesel, délka {delka}, entropie {H:.2f} bitů ({popisek})")
 
 
def kopiruj():
    vybrane = tabulka.selection()
    if not vybrane:
        CTkMessagebox(title="Upozornění", message="Nejdřív označte heslo, které chcete kopírovat.", icon="warning", master=app)
        return
    heslo = tabulka.item(vybrane[0])["values"][1]
    app.clipboard_clear()
    app.clipboard_append(str(heslo))

    CTkMessagebox(title="Hotovo", message="Heslo bylo zkopírováno do schránky.", icon="info", master=app)
    
    zapis_log("Heslo zkopírováno do schránky")

def zkontroluj_unik():
    vybrane = tabulka.selection()

    if not vybrane:
        CTkMessagebox(
            title="Upozornění",
            message="Nejdřív označte heslo, které chcete zkontrolovat.",
            icon="warning",
            master=app
        )
        return

    heslo = str(tabulka.item(vybrane[0])["values"][1])

    # SHA-1 hash hesla
    hash_hesla = hashlib.sha1(heslo.encode("utf-8")).hexdigest().upper()

    # K-anonymita: odešle se pouze prvních 5 znaků
    prefix = hash_hesla[:5]
    suffix = hash_hesla[5:]

    url = f"https://api.pwnedpasswords.com/range/{prefix}"

    try:
        odpoved = requests.get(
            url,
            headers={
                "Add-Padding": "true",
                "User-Agent": "GeneratorHesel"
            },
            timeout=10
        )

        odpoved.raise_for_status()

        for radek in odpoved.text.splitlines():
            nalezeny_hash, pocet = radek.split(":")

            if nalezeny_hash == suffix:
                pocet_vyskytu = int(pocet)

                if pocet_vyskytu > 0:
                    CTkMessagebox(
                        title="Únik hesla",
                        message=f"Heslo bylo nalezeno v databázi úniků.\n"
                                f"Počet výskytů: {pocet_vyskytu}",
                        icon="warning",
                        master=app
                    )
                    zapis_log("Kontrola HIBP: heslo nalezeno v databázi.")
                    return

        CTkMessagebox(
            title="Heslo nenalezeno",
            message="Heslo nebylo nalezeno v databázi známých úniků.",
            icon="info",
            master=app
        )

        zapis_log("Kontrola HIBP: heslo nebylo nalezeno.")

    except requests.RequestException:
        CTkMessagebox(
            title="Chyba připojení",
            message="Nepodařilo se spojit s Have I Been Pwned.",
            icon="cancel",
            master=app
        )
        zapis_log("Kontrola HIBP: chyba připojení.")
 
 
def vymaz():
    global cislo_hesla

    for radek in tabulka.get_children():
        tabulka.delete(radek)

    cislo_hesla = 1

    CTkMessagebox(title="Hotovo", message="Tabulka byla úspěšně vymazána.", icon="info", master=app)

    zapis_log("Tabulka vymazána")
 
 
# --- Tlačítka ---
tlacitka = ctk.CTkFrame(app, fg_color="transparent")
tlacitka.pack(fill="x", padx=20, pady=(0, 20))
tlacitka.columnconfigure(0, weight=2)
tlacitka.columnconfigure((1, 2), weight=1)
tlacitka.columnconfigure(3, weight=1)
 
ctk.CTkButton(tlacitka, text="Vygenerovat", command=generuj, font=font(15, True),
              height=48, corner_radius=8, fg_color="#5c1d17", hover_color="#7a2820",
              border_color="#e04a3a", border_width=1).grid(row=0, column=0, padx=5, sticky="ew")
 
ctk.CTkButton(tlacitka, text="Kopírovat heslo", command=kopiruj, font=font(13),
              height=48, corner_radius=8, fg_color=KARTA, hover_color=OBRYS,
              border_color=OBRYS, border_width=1).grid(row=0, column=1, padx=5, sticky="ew")
 
ctk.CTkButton(tlacitka, text="Vymazat", command=vymaz, font=font(13),
              height=48, corner_radius=8, fg_color=KARTA, hover_color="#5c1d17",
              border_color=OBRYS, border_width=1).grid(row=0, column=2, padx=5, sticky="ew")

ctk.CTkButton(tlacitka, text="Kontrola úniku", command=zkontroluj_unik, font=font(13),
              height=48, corner_radius=8, fg_color=KARTA, hover_color=OBRYS,
              border_color=OBRYS, border_width=1).grid(row=0, column=3, padx=5, sticky="ew")
 
zapis_log("Aplikace spuštěna")
app.mainloop()
 