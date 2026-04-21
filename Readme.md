# 🌱 Samozavlažovací systém (IoT – Flask + MQTT)

## 📌 Popis projektu
Tento projekt je samozavlažovací systém založený na mikrokontroléru, který pravidelně měří vlhkost půdy a odesílá data do webové aplikace. Data jsou zobrazována v grafické podobě a uživatel může systém vzdáleně konfigurovat.

---

## ⚙️ Funkce systému

### 🌡️ Měření vlhkosti
- mikrokontrolér pravidelně měří vlhkost půdy
- data se odesílají přes MQTT do serveru
- ukládání a zobrazení historie měření

### 🌐 Webové rozhraní
- zobrazení grafů vlhkosti
- přehled historie měření
- stav zavlažování

### 🚿 Ovládání zavlažování
Uživatel může nastavit:
- interval měření
- práh vlhkosti pro spuštění čerpadla
- dobu běhu čerpadla

---

## 📡 Komunikace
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

## 🧠 Použité technologie
- Python (Flask)
- MQTT (broker EMQX)
- SQLite databáze
- HTML/CSS/JS frontend
- mikrokontrolér (např. Raspberry Pi Pico / ESP)

---

## 🚀 Shrnutí
Projekt představuje chytré zavlažování, které automaticky reaguje na stav půdy a umožňuje uživatelské nastavení přes webové rozhraní.