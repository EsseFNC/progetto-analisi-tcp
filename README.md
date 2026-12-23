# Progetto di GNS3 - Analisi Pacchetti TCP

> Ho anche voglia di fare, oltre che voglia di farmi - Lazza in "Lario"

## To-Do:

- ~controllare codice data_analyzer.py~
- ~controllare le formule rimanenti (e quindi i risultati)~
- ~controllare throughput medio, totale e massimo~
- publish repo
- ~fix data not being parsed~

## Come far partire il progetto

### Clonare la repo:

Per clonare una repository in una determinata directory, aprire il terminale e scrivere:

```bash
  git clone <link repo>
```
Il link della repo si trova il tasto verde con scritto "<> code".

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