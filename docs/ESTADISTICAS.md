# Estadísticas

Cifras del proyecto, contadas sobre los archivos publicados en `traduccion/` y
sobre los datos originales del juego.

## Cobertura

| | Valor |
|---|---|
| Campos en el juego | 900 |
| Campos con texto en el MSD español | 841 |
| Mensajes en el español oficial (841 campos con texto) | 22.474 |
| Mensajes del español oficial en los 755 campos traducidos | 21.397 |
| **Campos traducidos** | **755** (89,8 % de los 841) |
| **Mensajes traducidos** | **21.398** (95,2 %) |
| Campos sin traducir | 128 (826 mensajes con texto, 3,7 %) |

Los 128 campos sin traducir son casi todos mapas de prueba (`test*`), secciones
con MSD vacío, datos corruptos (`bccent12`, `ebinmid*`, `bgroom_2`…) o casos
conocidos (`tmdome1`). Ver [`METODO.md`](METODO.md).

## Qué se conserva y qué se reescribe

| | Valor |
|---|---|
| Mensajes byte a byte idénticos al español oficial | **11.357** |
| Mensajes reescritos | **10.041** |
| Campos con algún cambio | 558 |
| Campos sin cambios | 197 |
| Pares de comillas `“ ”` | 4.387 |
| Comillas `« »` | 0 |

## Nombres propios (755 campos)

| | Oficial | Aquí |
|---|---|---|
| Cid | «Kramer» 253, «Cid» 5 | **Cid 286**, Kramer 4 |
| Ellone | «Eleone» 277, «Ellone» 0 | **Ellone 284**, Eleone 0 |
| Caraway | «Calway» 102, «Caraway» 0 | **Caraway 102**, Calway 0 |
| Seed / SeeD | Seed 203, Seeds 173 | Seed 297, Seeds 94 |
| Rango 大佐 | «General» 61, «coronel» 0 | **coronel 69** |
| Rango 少佐 | «mayor» 22 | mayor (solo 少佐) |
| Jardín | «jardín» 791 + «Jardín» 145 | Jardín 714, jardín 125 |

## Reglas de Triple Triad (menciones)

| Oficial | Aquí |
|---|---|
| abierto 360 | abierto 360 |
| igual 383 | igual 766 |
| suma 353 | suma 356 |
| elemental 358 | elemental 359 |
| mano mezclada 353 | **mano aleatoria 355** |
| hasta la muerte 353 | **muerte súbita 355** |
| otro intento 353 | **repetición 355** |
| pared 358 | **muro igual 355** |
| «Sudden Death» 2 | 0 |

## Control de calidad

| Comprobación | Resultado |
|---|---|
| `validate.py` (755 campos) | 1 incidencia conocida, `tgroom2` (un mensaje JP más que el ES, se añade al final) |
| Comillas descompensadas | 0 |
| Mensajes vacíos donde el ES tiene texto | 0 |
| Líneas de más de 46 caracteres | 7 (el español oficial tiene 12) |
| Presupuesto de bytes (`budget.py`) | 0 campos se pasan |
| Parcheado (`patch_all.py`) | 0 pendientes, 0 que no caben |
| `verify_work.py` | TODO OK |
| `verify_game.py` sobre la instalación | **755 OK, 0 MAL** |

## Longitud

- Mensajes: 21.398.
- Longitud media: 55,5 caracteres.
- Mensaje más largo: 1.401 caracteres.
