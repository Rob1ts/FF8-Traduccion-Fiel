# Cambios

## v1.0.1 (2026-12-10)

Correcciones de la revisión de `herramientas/` (la traducción no cambia).

- `ff8codec`: `dec_jp` unificado en una sola función (se elimina el bucle muerto
  duplicado); la lectura de la tabla JP usa `3 * 224` en vez de un `672` mágico;
  documentada la superposición de `0x91` en la tabla occidental.
- `fslib`: `lz4_block_decompress` ya no puede lanzar `IndexError` con bloques
  truncados (valida con `ValueError`); `open_archive` cierra los ficheros.
- `packfield`: `read_entry` admite entradas LZSS (`comp = 1`); `patch_field`
  lanza una excepción en vez de usar `assert`.
- `zzzpatch`: los nombres del índice se re-codifican sin pérdida (`latin-1`) y el
  tamaño del índice se valida con `raise`, no con `assert` (que desaparece con
  `python -O`).
- `patch_all`: el índice se guarda aunque falle una escritura, para no dejar
  `field.fi` y `field.fs` incoherentes.
- `budget`: informa de los campos sin MSD español en vez de abortar.
- `extract_msd`: los MSD que no se pueden leer se cuentan y se muestran.
- Limpieza menor: import y variable sin usar, ficheros abiertos con `with`.
- Verificado contra la instalación real: 755 campos, 0 fuera de presupuesto,
  `verify_game` 755 correctos / 0 incorrectos.

## v1.0.0 (2026-12-08)

Primera versión pública.

- Retraducción al español de España de 755 campos de texto de FINAL FANTASY VIII
  Remastered, partiendo del japonés: 21.398 mensajes (95,2 % del juego).
- 11.357 mensajes idénticos al español oficial; 10.041 reescritos.
- Glosario unificado: Cid, Ellone, Caraway, Hyne, reglas de Triple Triad, rangos
  (coronel/mayor), comillas `“ ”`.
- Corrección de errores del texto oficial: texto en inglés, duplicados, mensajes
  intercambiados, destinos mal asignados y numeración de mensajes.
- Herramientas de extracción, parcheado (aditivo y reversible), presupuesto de
  espacio y verificación incluidas.
- Parche verificado sobre la instalación real: 755 campos correctos, 0 incorrectos.
