# Herramientas

Scripts en Python 3 (sin dependencias externas) para extraer, parchear, verificar
y volcar el texto de FINAL FANTASY VIII Remastered. Todos leen datos de tu propia
instalación; no incluyen archivos del juego.

## Flujo de instalación

| Script | Qué hace |
|---|---|
| `prepare.py` | Extrae `data\field.fi`, `data\field.fl` y `data\field.fs` de `main.zzz` a `ext/data/`. |
| `patch_all.py` | Aplica todos los `traduccion/*.json` a `work/field.fs` (simula por defecto; `--write` escribe). Comprueba el espacio de cada campo. |
| `assemble.py` | Ensambla `work/field.fi` + `work/field.fs` dentro de `main.zzz` (aditivo y reversible). `--restore` recupera el índice original. |
| `verify_game.py` | Comprueba que `main.zzz` contiene exactamente la traducción publicada. |
| `verify_work.py` | Comprueba que `work/field.fs` contiene exactamente la traducción publicada. |
| `budget.py` | Informa del espacio libre de cada campo. |

## Utilidades

| Script | Qué hace |
|---|---|
| `ff8codec.py` | Códec del texto: juego de caracteres occidental y glifos japoneses de dos bytes. |
| `fslib.py` | Lectura de los archivos internos (índice de entradas, descompresión LZ4). |
| `lz4pack.py` | Compresión LZ4 de bloques para reempaquetar entradas. |
| `zzzpatch.py` | Lectura/escritura del índice de `main.zzz` y parcheado aditivo con copia de seguridad. |
| `packfield.py` | Reconstruye un archivo interno de campo con un MSD sustituido. |
| `extract_msd.py` | Saca los MSD de un campo. |
| `dump_field.py` | Muestra el japonés, el español oficial y la traducción de un campo. |
| `corpus.py` | Genera el corpus de mensajes (`out/corpus.jsonl`). |
| `validate.py` | Validación por campo: número de mensajes, tokens, comillas, vacíos y longitud. |
| `sysfnt_jp.txt` | Tabla de glifos del tipo de letra japonés del sistema (tabla 0). |

## Ejemplo

```powershell
python herramientas\prepare.py --game "D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz"
python herramientas\patch_all.py --write
python herramientas\assemble.py --game "D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz" --write
python herramientas\verify_game.py --game "D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz"
```

Guía completa: [`../docs/INSTALACION.md`](../docs/INSTALACION.md).
