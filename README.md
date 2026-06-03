# ZADANIE 2 - Łańcuch CI/CD (GitHub Actions)

**Imię i Nazwisko:** [Krzysztof Charuk]
**Grupa:** [6.2]

---

## 1. Analiza zastosowanego Łańcucha DevSecOps

Zgodnie z wymaganiami zadania wdrożono zautomatyzowany łańcuch CI/CD w usłudze GitHub Actions. Wykorzystano oficjalne akcje środowiska Docker (m.in. `setup-buildx-action`, `login-action`, `metadata-action`).
Z uwagi na to, że silnik BuildKit w trybie wieloarchitekturowym wysyła obraz do rejestru w locie, wdrożono potok dwuetapowy w celu spełnienia wymogu punktu C:
1. Budowa lokalnego obrazu i weryfikacja jego podatności skanerem **Trivy** (`exit-code: '1'`).
2. Dopiero po uzyskaniu kodu sukcesu (brak podatności CRITICAL i HIGH) następuje ponowna budowa w środowisku multi-arch (`linux/amd64` oraz `linux/arm64`) i publikacja do rejestru **ghcr.io**. Dzięki danym Cache proces ten nie wymaga ponownej kompilacji warstw.

---

## 2. Strategia Tagowania i Cache (Zadanie na dodatkowe punkty)

### 2.1. Tagowanie Obrazów Produkcyjnych (ghcr.io)
Do automatycznego tagowania użyłem oficjalnej akcji `docker/metadata-action`. Wybrałem dwa schematy przypisywania etykiet:
* **Tag z hashem commita (np. `sha-a1b2c3d4`):** 
  * *Uzasadnienie:* Dzięki temu po spojrzeniu na pobrany obraz od razu wiem, z jakiej dokładnie wersji kodu na GitHubie został on zbudowany. Unikalny tag dla każdej zmiany pozwala łatwo cofnąć wersję w razie błędu (tzw. niezmienność).
* **Tag `latest`:** Dodawany tylko wtedy, gdy budowanie odbywa się na głównej gałęzi `main`.
  * *Uzasadnienie:* Wygoda podczas testowania. Dzięki temu można szybko pobrać najnowszą działającą wersję bez konieczności szukania i kopiowania dokładnego hasha commita.

### 2.2. Użycie pamięci Cache (DockerHub)
Skonfigurowałem zewnętrzny cache korzystający z DockerHuba (`type=registry`) w trybie `mode=max` (co oznacza eksportowanie również warstw pośrednich z wieloetapowego budowania). 
* **Osobne repozytorium `exercise2-cache:max`:**
  * *Uzasadnienie:* GitHub Actions przy każdym uruchomieniu odpala się na nowej, czystej maszynie wirtualnej (runnerze), dlatego lokalny cache (`local` / `inline`) by się nie sprawdził. Przesyłanie cache'u na zewnątrz do DockerHuba drastycznie przyspiesza kolejne kompilacje. Dodatkowo zdecydowałem się na wysyłanie go do **zupełnie osobnego repozytorium** (`exercise2-cache`), a nie produkcyjnego. Dzięki temu unikam "zaśmiecania" głównego rejestru z aplikacją setkami niezrozumiałych plików.
