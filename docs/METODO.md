# Método de traducción

Este documento explica cómo se ha hecho la traducción, de qué datos parte y qué
comprobaciones se aplicaron antes de dar el trabajo por terminado.

## 1. Objetivo y criterio

- **Origen:** el texto **japonés** del juego (`*_jp.msd`), no la traducción oficial.
- **Destino:** español de España (`es`), registro natural, tuteo entre estudiantes.
- **Criterio de fidelidad:** se traduce lo que dice el japonés y se mantiene su
  estructura (pages, saltos de línea, colores, iconos y variables).
- **Criterio de cohesión:** mismas palabras para las mismas cosas en todo el juego
  (ver [`GLOSARIO.md`](GLOSARIO.md)).

La traducción oficial española se usó solo como referencia de terminología y de
longitud. Cuando el japonés y el español oficial discrepan, manda el japonés.

## 2. Estructura de los datos del juego

```
main.zzz                      archivo contenedor con índice
 └─ data\field.fi             índice de campos: 2700 entradas de 12 bytes
    data\field.fl             lista de nombres (CP1252)
    data\field.fs             datos: 900 campos
     └─ <campo>.fs            archivo interno de cada campo
        └─ <campo>_jp.msd    texto japonés
           <campo>_es.msd    texto español oficial
           <campo>_en.msd, _fr.msd, _de.msd, _it.msd
           <campo>_*.jsm      bytecode de los eventos del campo
```

Cada entrada del índice exterior es `(usize, offset, comp)`; con `comp = 2` el
bloque está comprimido con LZ4. Un **MSD** es una cabecera con `n` offsets
absolutos seguida de `n` cadenas terminadas en `0x00`.

## 3. Decodificación del japonés

El japonés usa un juego de caracteres doble:

- Un byte normal se busca en la tabla del tipo de letra del sistema
  (`sysfnt_jp.txt`, tabla 0).
- Los bytes `0x19`, `0x1A` y `0x1B` introducen las tablas 1, 2 y 3.
- `0x1C` introduce un kanji del tipo de letra propio del campo, que no se puede
  descodificar: se marca como `{JpNNN}`.

Los `{JpNNN}` se interpretaron por contexto, con ayuda del inglés y del español
oficial del mismo mensaje. Es la principal limitación de la lectura del original y
la razón por la que el texto final se contrastó palabra a palabra.

## 4. Traducción

- Se recorrió el juego **mensaje a mensaje**, campo a campo (900 campos; 841 con
  texto en el MSD español; 22.474 mensajes).
- Se fijó un **glosario cerrado** (nombres, lugares, rangos, reglas de cartas,
  términos como SeeD/Seed, Jardín, G.F.) y una guía de estilo con el tono de cada
  personaje.
- Los tokens dinámicos (`{Name30}`, `{Loc22}`, `{Var31}`, `{Icon26}`, `{Color25}`…)
  se conservan tal cual, o se ajustan solo cuando el japonés usa otro distinto.
- Las comillas del juego son `“ ”` (glifos `0x3F`/`0x3E`). No se usa `«»` ni la
  comilla recta `"`, que no se puede codificar con el tipo de letra occidental.
- Cuando el japonés no tiene mensaje pero el español oficial sí, se conserva el
  texto oficial para no dejar huecos que el juego mostraría en blanco.

## 5. Codificación y espacio

- El texto se codifica con el juego de caracteres occidental del juego. Los
  caracteres que no existen en él (`→`, `ª`, `'`, `"`) se sustituyen por su
  equivalente codificable.
- Cada campo tiene un **presupuesto de bytes**: el tamaño de la entrada MSD
  española original dentro del archivo interno. El MSD parcheado no puede ser
  mayor; si sobra espacio se rellena con `0x00`. La herramienta `budget.py`
  comprueba el presupuesto de los 755 campos (0 se pasan).
- Los códigos de control se mantienen: `0x00` fin, `0x01` página, `0x02` salto,
  `0x03` nombre, `0x04` variable, `0x05` icono, `0x06` color, `0x09` espera,
  `0x0A` valor, `0x0C` G.F., `0x0E` lugar.

## 6. Parcheado del juego

El parche es **aditivo y reversible**:

1. Se reconstruye cada archivo interno de campo con el MSD español sustituido
   (mismo número de mensajes, mismo tamaño máximo) y se añade al final de
   `field.fs`.
2. Se reescribe solo la entrada de ese campo en `field.fi`.
3. `assemble.py` trunca `main.zzz` al tamaño del índice original y añade al final
   `field.fi` y `field.fs` nuevos, reescribiendo solo sus dos entradas.

Los datos originales siguen en el archivo, solo dejan de estar referenciados, por
lo que `assemble.py --restore` devuelve el juego a su estado original exacto (se
comprobó: SHA-1 idéntico al `main.zzz` original).

## 7. Control de calidad

Antes de publicar se hicieron varias pasadas:

- **Validación por campo** (`validate.py`): número de mensajes, tokens dinámicos
  frente al japonés y al español, comillas balanceadas, mensajes vacíos y longitud
  de línea. Resultado final: 755 campos, 1 incidencia conocida (`tgroom2`, que
  tiene un mensaje japonés más y se añade al final).
- **Presupuesto de espacio** (`budget.py`): 0 campos se pasan del tamaño.
- **Coherencia**: se comparó la numeración de mensajes con la del MSD español
  original (el bytecode `.jsm` que se conserva es el español) y se realinearon los
  campos en los que la numeración española añadía o quitaba mensajes
  (`bghall_1`, `bghall_2`, `bghall_7`, `bghoke_1`, `crodin1`, `cwwood5`,
  `crview1`, `fhdeck4a`, `bgrank1`).
- **Verificación final** sobre la instalación real (`verify_game.py`):
  755 campos correctos, 0 incorrectos.

## 8. Aviso de IA y limitaciones

Esta traducción se ha realizado con **inteligencia artificial**: el modelo
**DeepSeek v4.1 Flash 1017**, con dirección humana del proyecto: glosario cerrado,
instrucciones de estilo, revisión por lotes y scripts de comprobación.

Limitaciones conocidas:

- Los kanji marcados `{JpNNN}` se deducen por contexto; en algún caso aislado el
  matiz puede diferir del original.
- `tmdome1` no se ha parcheado: su mensaje japonés no tiene hueco en la entrada
  española y exigiría ampliar el archivo interno.
- `bgroom_2` se ha dejado fuera: el texto japonés está dañado y el español oficial
  no es fiable.
- 128 campos no se han traducido: casi todos son mapas de prueba (`test*`),
  secciones con MSD vacío o datos corruptos; suponen 826 mensajes con texto
  (3,7 % del juego).
- Los menús y textos de sistema que ya están en español no se han retraducido.
