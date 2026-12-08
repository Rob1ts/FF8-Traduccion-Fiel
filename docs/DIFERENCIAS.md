# Diferencias con la traducción oficial al español

La traducción oficial española del Remastered es correcta en muchos tramos (de
hecho, **11.357 mensajes** se conservan byte a byte), pero comete errores
sistemáticos de nombres y de rango, deja texto en inglés y tiene incoherencias
puntuales. Esta traducción parte del japonés y corrige lo detectado.

## Nombres propios

| Personaje | Oficial | Esta traducción | Veces (oficial → aquí) |
|---|---|---|---|
| Cid Kramer | «Kramer» para el personaje | **Cid** (Kramer solo como apellido) | 253 → Cid 286 |
| Ellone | «Eleone» | **Ellone** | 277 → 284 |
| Caraway | «Calway» | **Caraway** | 102 → 102 |
| Hyne (la diosa) | no aparece con ese nombre | **Hyne** | 0 → 18 |
| Joker | «Joker» | **Jóker** | 47 → 47 |
| Trébol | «Trebol» | **Trébol** | 27 → 27 |

(«Veces» cuenta las apariciones del nombre en los 755 campos traducidos, sumando
las dos variantes de cada fila.)

## Rangos militares

El japonés distingue 大佐 (`coronel`) y 少佐 (`mayor`). La oficial traduce 大佐 a
menudo como «General» y 少佐 como «mayor»:

- Oficial: `General` 61 veces, `mayor` 22, `coronel` **0**.
- Aquí: **coronel** 69 veces (y «mayor» solo para 少佐).

Ejemplo (`gflain11`):

```
Oficial: ─Con un oficial del ejército. ¿Capitán Calway, se llamaba?
Aquí:    ─Con un oficial del ejército. ¿Mayor Caraway, se llamaba?
```

## Reglas de Triple Triad

Los nombres de las reglas estaban mezclados (y dos en inglés):

| Oficial | Aquí |
|---|---|
| «mano mezclada» | **mano aleatoria** |
| «hasta la muerte» | **muerte súbita** |
| «otro intento» | **repetición** |
| «pared» | **muro igual** |
| «abierto», «igual», «suma», «elemental» | igual |
| «Sudden Death» (2 en `gfhtl1`) | **muerte súbita** |

También se ha unificado su redacción canónica:

```
Oficial: La regla “abierto” se ha propagado a esta región.
Aquí:    La regla “abierto” se ha difundido aquí.
Oficial: La regla “abierto” ha sido abolida en esta región.
Aquí:    La regla “abierto” ha caído en desuso aquí.
```

La indicación del lugar («aquí», «por este Jardín», «en Galbadia») se toma del
japonés de cada mensaje.

## Comillas

El tipo de letra occidental del juego solo tiene las comillas “ ” (glifos
`0x3F`/`0x3E`). La oficial mezcla `«»` (920/918) con `“”` (4014/4025). Aquí se usan
solo `“ ”` (4.387 pares, 0 de `«»`).

## Texto que la oficial dejó en inglés

`gfhtl1` está **íntegramente en inglés** en la versión oficial (36 mensajes
distintos). Ejemplo:

```
Oficial: “1F is the restaurant, 2F is the hotel.
          It costs (x)Gil for a room.”
Aquí:    “Planta 1: restaurante.
          Planta 2: Lovely Hotel.
          La estancia cuesta (x) guiles.”
```

## Errores e incoherencias del texto oficial

- **Duplicados**: `sscont1[14]` (y otros): «…combinando las **las** reglas de {Loc20}…».
- **Mensajes intercambiados**: en `bgroad_5` el aviso «faltan cartas» y una línea
  de reglas están cambiados de sitio entre `[46]` y `[54]` respecto al japonés.
- **Destinos mal asignados**: en `ephall1[64-68]` la Reina anuncia destinos que no
  corresponden con el japonés (la oficial dice Centra donde el japonés dice Dollet,
  etc.).
- **Género**: `sefront2` llama «Seed blanca» a un Seed, pero en el resto del juego
  es «Seed blanco». Aquí se usa **Seed blanco**.
- **Líneas vacías o rotas**: la oficial deja algunos mensajes vacíos donde el
  japonés tiene texto (p. ej. `bghall_7[13]`, `bghall_1[62]`).

## Numeración de mensajes

El bytecode de eventos (`.jsm`) que se conserva es el de la versión española, y su
numeración de mensajes no siempre coincide con la japonesa: en varios campos la
oficial insertó mensajes extra. Se comprobó campo por campo y se alineó nuestra
traducción a la numeración española (`bghall_1`, `bghall_2`, `bghall_7`,
`bghoke_1`, `crodin1`, `cwwood5`, `crview1`, `fhdeck4a`, `bgrank1`), conservando el
texto oficial en los huecos que no existen en japonés. Así ningún diálogo aparece
desplazado.

## Resumen numérico

| | Oficial | Aquí |
|---|---|---|
| Mensajes (755 campos) | 21.397 | 21.398 |
| Idénticos al oficial | — | **11.357** |
| Reescritos | — | **10.041** |
| Campos sin cambios | — | 197 |
| Campos con cambios | — | 558 |
