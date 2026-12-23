# Progetto di GNS3 - Analisi Pacchetti TCP

> Ho anche voglia di fare, oltre che voglia di farmi - Lazza in "Lario"

## Premessa:

Leggete tutto il README prima di provare a runnare data_analyzer.py
sennò zio perone che avete il cock piccolo.

## Come far partire il progetto

### Clonare la repo:

Per clonare una repository in una determinata directory, aprire il terminale e scrivere:

```bash
  git clone https://github.com/EsseFNC/progetto-analisi-tcp.git
```
Il link della repo si trova il tasto verde con scritto `<> code`.

### Creare il Virutal Environment:

Per creare un Virtual Environment di Python (venv) nella directory della repo:

```bash
  python -m venv 
```

Per attivarla su Windows:

```bash
  .venv\Scripts\activate 
```

Per attivarla su Linux/MacOS:

```bash
  source .venv/Scripts/activate
```

**OSS:** farlo fare a vscode la gasa di più

### Scaricare i moduli necessari

Per scaricare i moduli necessare per parsare, calcolare e creare la varie tabelle:


```bash
  pip install requirements.txt 
```

## Prima di avviare lo script (`data_analyzer.py`):

Assicurarsi di aver sostituito i FILE ESEMPIO (cioè i miei) nella cartella `pcap` con i vostri file esportati da wireshark, altrimenti lo script darà errore/produrrà risultati non congrui ai vostri dati

Date un'occhiata ai commenti nel main, in quanto ci sono linee guida fondamentali 
per runnare il codice al primo colpo senza perderci tempo dietro (l'ha fatto copilot per noi, quindi
non vedo perché perderne ulteriormente)

Infine, ricordati di non avere MK e MiniPekka nello stesso deck su Clash Royale. Ciò porterà
l'autodistruzione immediata del dispositivo su cui stai provando a runnare `data_analyzer.py` 