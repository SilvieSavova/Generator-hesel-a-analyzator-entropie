import secrets
import string
import math
import sys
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
 
 
# --- Tabulka ---
styl = ttk.Style()
styl.theme_use("clam")
styl.configure("Treeview", background=VYPLN, foreground=TEXT, fieldbackground=VYPLN, rowheight=30, borderwidth=0, font=(FONT, 12))
styl.configure("Treeview.Heading", background=KARTA, foreground=TEXT_SLABY, font=(FONT, 11, "bold"), borderwidth=0, relief="flat")
styl.map("Treeview", background=[("selected", CERVENA)], foreground=[("selected", "white")])
styl.map("Treeview.Heading", background=[("active", OBRYS)])
 
tabulka = ttk.Treeview(app, columns=("c", "heslo", "entropie", "sila"), show="headings", height=10)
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
 
ctk.CTkButton(tlacitka, text="Vygenerovat", command=generuj, font=font(15, True),
              height=48, corner_radius=8, fg_color="#5c1d17", hover_color="#7a2820",
              border_color="#e04a3a", border_width=1).grid(row=0, column=0, padx=5, sticky="ew")
 
ctk.CTkButton(tlacitka, text="Kopírovat vybrané", command=kopiruj, font=font(13),
              height=48, corner_radius=8, fg_color=KARTA, hover_color=OBRYS,
              border_color=OBRYS, border_width=1).grid(row=0, column=1, padx=5, sticky="ew")
 
ctk.CTkButton(tlacitka, text="Vymazat", command=vymaz, font=font(13),
              height=48, corner_radius=8, fg_color=KARTA, hover_color="#5c1d17",
              border_color=OBRYS, border_width=1).grid(row=0, column=2, padx=5, sticky="ew")
 
zapis_log("Aplikace spuštěna")
app.mainloop()
 