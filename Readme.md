# Samozavlažovací systém (IoT – Flask + MQTT)

## Popis projektu
Tento projekt je samozavlažovací systém založený na mikrokontroléru, který pravidelně měří vlhkost půdy a odesílá data do webové aplikace. Data jsou zobrazována v grafické podobě a uživatel může systém vzdáleně konfigurovat.

---

## Funkce systému

### Měření vlhkosti
- mikrokontrolér pravidelně měří vlhkost půdy
- data se odesílají přes MQTT do serveru
- ukládání a zobrazení historie měření

### Webové rozhraní
- zobrazení grafů vlhkosti
- zobrazení dat o provozu čerpadla
- přehled historie měření
- stav zavlažování

### Ovládání zavlažování
Uživatel může nastavit:
- interval měření
- práh vlhkosti pro spuštění čerpadla
- dobu běhu čerpadla

---

## Komunikace
- MQTT protokol pro přenos dat mezi mikrokontrolérem a serverem
- Flask backend zpracovává data a poskytuje API i webové rozhraní

---

## 💡 Princip fungování
1. Mikrokontrolér měří vlhkost půdy
2. Odesílá data na server
3. Webová aplikace data ukládá a zobrazuje
4. Pokud vlhkost klesne pod nastavenou hranici, spustí se čerpadlo
5. Uživatel může celý systém nastavovat přes web

---

## Použité technologie
- Python (Flask)
- MQTT (broker EMQX)
- SQLite databáze
- HTML frontend
- mikrokontrolér Raspberry Pi Pico

---

## Spuštění projektu

1. Klonování repozitáře
´´´
git clone https://github.com/jonondrej12/smart-plant-watering.git
cd smart-plant-watering
´´´

2) Vytvoření virtuálního prostředí
´´´
python -m venv venv
´´´

3) Aktivace venv
´´´
venv\Scripts\activate
´´´

4) Instalace závislostí
´´´
pip install -r requirements.txt
´´´

5) Spuštění aplikace
´´´
python main.py
´´´

6) Otevření v prohlížeči
´´´
http://localhost:3000
´´´