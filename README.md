# VSC-Inventario_SW

Questo progetto raccoglie un semplice inventario del software installato su un client Windows e genera un archivio riutilizzabile per future reinstallazioni.

## Funzionalità
- Scansione dei programmi installati tramite il registro Windows
- Produzione di un file JSON e CSV con nome, versione, editore e data di installazione
- Archivio dei risultati nella cartella archive/

## Esecuzione
Da terminale, eseguire:

```bash
python inventory_software.py
```

## Test
```bash
python -m unittest discover -s tests -v
```
