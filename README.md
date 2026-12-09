# Generátor hesel a analýza entropie

## Instalace a spuštění
Aplikace vyžaduje Python 3 a následující knihovny:
- `customtkinter`
- `CTkMessagebox`
- `requests` (pro kontrolu úniku hesel přes Have I Been Pwned)

Instalace potřebných knihoven:
```bash
pip install customtkinter CTkMessagebox requests
```

Spuštění aplikace:
```bash
python main.py
```

## Popis projektu 
Aplikace s grafickým rozhraním (customtkinter), která:
- generuje bezpečná náhodná hesla zvolené délky a složení,
- počítá jejich entropii v bitech a hodnotí sílu hesla,
- umožňuje analyzovat vlastní heslo zadané uživatelem (entropie a kontrola úniku),
- kontroluje hesla v databázi uniklých hesel Have I Been Pwned. Odesílá se jen prvních 5 znaků SHA-1 hashu hesla, takže samotné heslo aplikaci neopustí.

## Záměr
Vytvoření programu pro generování bezpečných a silných hesel, která nebyla prolomena.

## Log pokroku

### 13. 10. 2026
- Nahrání souboru `main.py`.
- Vytvoření README.md pro dokumentaci projektu a evidenci pokroku

### 27. 10. 2026
- Rozšíření možností generování hesel o opakované generování a změnu parametrů
- Přidání pořadového číslování vygenerovaných hesel
- Přidání hromadného generování hesel
- Úprava ovládání programu pro možnost pokračování v generování nebo ukončení aplikace

### 8. 12. 2026
- Vytvoření grafického rozhraní pro generátor hesel a analýzy entropie

### 9. 12. 2026
- Přidání kontroly úniku hesel přes Have I Been Pwned (SHA-1, k-anonymita)
- Přidání analýzy vlastního hesla zadaného uživatelem (entropie a kontrola úniku)
- Doplnění sekce Instalace a spuštění do README
