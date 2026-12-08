# Instalación

Parchea **FINAL FANTASY VIII Remastered** (PC/Steam) con la traducción. No se
distribuye ningún archivo del juego: el parche se aplica sobre tu propia copia.

## Requisitos

- Windows 10/11.
- FINAL FANTASY VIII Remastered instalado (Steam u otra tienda).
- Python 3.8 o superior.
- Unos 2 GB libres en el disco del juego (el parche añade ~584 MB a `main.zzz`).

## 1. Localiza `main.zzz`

Normalmente:

```
D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz
```

(En Steam suele estar en `...\steamapps\common\FINAL FANTASY VIII Remastered\`.)

## 2. Haz una copia de seguridad

```powershell
Copy-Item "D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz" "D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz.orig"
```

Aunque el parche es reversible, la copia es la forma más segura de volver atrás.

## 3. Instala la traducción

Desde la carpeta del repositorio:

```powershell
# Extrae field.fi / field.fl / field.fs del juego
python herramientas\prepare.py --game "D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz"

# Aplica los 755 campos traducidos (comprueba espacio antes de escribir)
python herramientas\patch_all.py --write

# Ensambla el nuevo main.zzz (aditivo: no borra los datos originales)
python herramientas\assemble.py --game "D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz" --write

# Verifica el resultado
python herramientas\verify_game.py --game "D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz"
```

Al final debe aparecer:

```
OK: 755  MAL: 0
VERIFY GAME OK
```

Puedes ver el espacio que se va a usar sin tocar nada ejecutando `patch_all.py` y
`assemble.py` sin `--write` (simulación).

## 4. Juega

Abre el juego con el idioma en **español**. No hace falta reinstalar ni mover nada.

## Desinstalar / volver al original

Opción A, restaurar el índice original (rápido, si conservas la carpeta `backup/`):

```powershell
python herramientas\assemble.py --game "D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz" --restore
```

Opción B, restaurar la copia de seguridad:

```powershell
Copy-Item "D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz.orig" "D:\Juegos\FINAL FANTASY VIII Remastered\main.zzz" -Force
```

## Problemas frecuentes

- **`PermissionError`**: cierra el juego y ejecuta la consola como administrador,
  o comprueba que `main.zzz` no es de solo lectura.
- **`falta --game o FF8_GAME`**: la ruta no existe o no se pasó; también puedes
  definir la variable de entorno `FF8_GAME`.
- **El juego muestra texto antiguo**: asegúrate de que el idioma del juego es
  español y de que `assemble.py --write` terminó con `ASSEMBLE OK`.
- **`no caben: N`** en `patch_all.py`: algún MSD no cabe en su hueco; no debería
  ocurrir con los archivos publicados (0 campos se pasan).
