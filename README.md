# FF8 — Traducción fiel al japonés (español de España)

Retraducción completa de **FINAL FANTASY VIII Remastered** tomando como fuente el
**texto japonés original**, no la traducción oficial al español. El objetivo no es
«otra versión» del mismo texto, sino recuperar lo que el japonés dice —y cómo lo
dice— con una terminología coherente en todo el juego.

- **Juego:** FINAL FANTASY VIII Remastered (PC / Steam).
- **Origen:** japonés (`jp`).
- **Destino:** español de España (`es`).
- **Cobertura:** 755 campos de texto, **21.398 mensajes**.
- **Estado:** traducción terminada, parcheada y verificada sobre la instalación real.

> **Aviso de IA.** Esta traducción se ha realizado con inteligencia artificial,
> concretamente con el modelo **DeepSeek v4.1 Flash 1017**, bajo dirección humana:
> glosario cerrado, revisión por lotes y comprobaciones automáticas de codificación,
> espacio y coherencia. Los detalles y las limitaciones se explican en
> [`docs/METODO.md`](docs/METODO.md).

---

## Qué cambia respecto a la traducción oficial

La traducción oficial española es sólida en muchos tramos, pero cometió errores
sistemáticos de nombres y de rango, dejó texto en inglés y arrastra incoherencias.
Aquí se corrigen todos los detectados. Los principales:

| Aspecto | Traducción oficial | Esta traducción |
|---|---|---|
| Cid | «Kramer» (253 veces) | **Cid** (Kramer solo como apellido) |
| Ellone | «Eleone» (277 veces) | **Ellone** |
| Caraway | «Calway» (102 veces) | **Caraway** |
| Rango 大佐 | «General» / «mayor» | **coronel** |
| Reglas de Triple Triad | nombres mezclados | **abierto, igual, suma, mano aleatoria, muerte súbita, repetición, muro igual, elemental** |
| Comillas | « » | **“ ”** (los únicos caracteres de comilla del font) |
| Texto en inglés | todo `gfhtl1` | todo en español |

También se han restaurado líneas que la versión oficial dejó vacías, se ha corregido
un mensaje duplicado/desplazado en `bg2f_2` y `bgroad_5`, y se han traducido mensajes
japoneses que la oficial no incluía. El detalle, con ejemplos lado a lado, está en
[`docs/DIFERENCIAS.md`](docs/DIFERENCIAS.md).

**No se ha reescrito lo que ya era correcto:** 11.357 mensajes siguen siendo
byte a byte idénticos a la traducción oficial. Se han reescrito 10.041.

---

## Contenido del repositorio

```
traduccion/          755 archivos JSON, uno por campo (texto final, mensaje a mensaje)
herramientas/        extractor, parcheador, verificador y utilidades (Python 3)
docs/                método, instalación, diferencias, glosario y estadísticas
```

Cada JSON es una lista de cadenas en el orden exacto de mensajes del campo. Incluye
los códigos de control del juego (`{NewPage}`, `{Wait30}`, `{Color22}`, `{Name30}`…),
que se conservan intactos.

---

## Instalación

Resumen; la guía completa está en [`docs/INSTALACION.md`](docs/INSTALACION.md).

```powershell
# 1. Copia de seguridad de main.zzz
# 2. Extrae los datos de campo
python herramientas\prepare.py --game "D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz"

# 3. Aplica la traducción (comprueba espacio y escribe work/field.fs)
python herramientas\patch_all.py --write

# 4. Ensambla el nuevo main.zzz (aditivo y reversible)
python herramientas\assemble.py --game "D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz" --write

# 5. Verifica
python herramientas\verify_game.py --game "D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz"
```

Requisitos: Windows, Python 3.8 o superior y unos 2 GB libres en el disco del juego.
El parche **no distribuye datos del juego**: se aplica sobre tu propia copia.

---

## Cómo se hizo

El proceso completo —formato `.zzz` → `field.fi/field.fs` → archivo interno → MSD,
decodificación del japonés, glosario, control de espacio y verificación— está
documentado en [`docs/METODO.md`](docs/METODO.md). Las cifras de cobertura y de
control de calidad están en [`docs/ESTADISTICAS.md`](docs/ESTADISTICAS.md).

---

## Limitaciones conocidas

- `tmdome1` no se ha podido parchear: su mensaje japonés no tiene hueco en la
  entrada española y exige ampliar el archivo interno (no implementado).
- `bgroom_2` se ha dejado fuera: el texto japonés está dañado y el español oficial
  no sirve de referencia fiable.
- Dos campos (`fhdeck4a`, `tgroom2`) tenían un mensaje japonés más que el español:
  en `fhdeck4a` se ha descartado el mensaje de prueba y en `tgroom2` se traduce y
  se añade al final del MSD.
- Los menús y textos de sistema que ya estaban en español no se han retraducido.

---

## Licencia y descargo

Copyright (C) 2026 Rob1ts.

- Todo el proyecto (herramientas, traducción y documentación): **GNU General
  Public License v3.0** (ver [`LICENSE`](LICENSE)).
- No se incluye ni se distribuye ningún archivo del juego. FINAL FANTASY VIII es
  propiedad de Square Enix. Este es un proyecto de fans sin ánimo de lucro.
