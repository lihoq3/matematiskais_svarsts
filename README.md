# Matemātiskā svārsta simulācija un analīze

Kursa darbs studiju kursā **BM0175 — Python izmantošana inženiertehnisku uzdevumu analīzei, simulācijai un vizualizācijai** (RTU).

## 1. Projekta apraksts un mērķis
Projekta mērķis ir izstrādāt interaktīvu Python tīmekļa lietotni matemātiskā svārsta kustības skaitliskai modelēšanai, vizualizācijai un teorētisko tuvinājumu pārbaudei.

Programma atrisina nelineāro diferenciālvienādojumu:
$$\ddot{\theta} + \gamma \dot{\theta} + \frac{g + \ddot{y}_p(t)}{L} \sin\theta = 0$$
un salīdzina iegūtos rezultātus ar klasisko mazo leņķu tuvinājumu ($T_0 = 2\pi\sqrt{L/g}$), ļaujot pētīt sākuma leņķa, sākuma ātruma, gaisa pretestības, brīvās krišanas paātrinājuma un piekāruma punkta svārstību ietekmi.

## 2. Projekta autori un ieguldījums
* **[1. studenta Vārds, Uzvārds: Viktors Lipins]** (apliecības Nr. `261RMB047`): matemātiskā un fizikālā modeļa izstrāde (`src/physics.py`), nelineārā diferenciālvienādojuma skaitliskā integrēšana ar `SciPy`, enerģijas un perioda kļūdu aprēķini.
* **[2. studenta Vārds, Uzvārds Valerijs Viktorovs]** (apliecības Nr. `261RMB060`): interaktīvās tīmekļa saskarnes un Canvas animācijas izstrāde (`src/app.py`), vektoru vizualizācija un rezultātu eksporta funkcionalitāte.
* **[3. studenta Vārds, Uzvārds: Maksims VIguļars]** (apliecības Nr. `261RMB064`): paraugdatu scenāriju sagatavošana (`data/sample_inputs.csv`), `Matplotlib` grafiku un fāzu portreta noformēšana, rezultātu testēšana un projekta pārskata / dokumentācijas sagatavošana.

## 3. Projekta struktūra
```text
pendulum-coursework/
├── .streamlit/
│   └── config.toml          # Lietotnes motīva un saskarnes konfigurācija
├── data/
│   └── sample_inputs.csv    # Paraugdati (dažādi simulācijas scenāriji)
├── results/                 # Saglabātie grafiki (.png) un aprēķinu tabulas (.csv)
├── src/
│   ├── physics.py           # Fizikālie aprēķini un ODU skaitliskā risināšana
│   └── app.py               # Streamlit lietotne, Canvas animācija un vizualizācija
├── README.md                # Projekta dokumentācija
└── requirements.txt         # Nepieciešamās Python bibliotēkas

Instalējiet nepieciešamās bibliotēkas: python -m pip install -r requirements.txt
Palaidiet lietotni: python -m streamlit run src/app.py