"""Mide dos versiones de cada fotografía y reúne los resultados en estudio.zip."""

import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import tempfile
import zipfile

import numpy as np
import PIL
from PIL import Image, ImageOps, features
from skimage.metrics import structural_similarity


BASE = Path(__file__).resolve().parent
CATEGORIAS = {"E": "Etiquetas", "T": "Texturas", "L": "Fondos lisos"}
TAMANOS = (800, 1200, 1600)
EXTENSIONES = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".avif"}
CALIDAD = 80


def abrir_foto(ruta):
    if ruta.suffix.lower() in {".heic", ".heif"}:
        try:
            from pillow_heif import register_heif_opener
            register_heif_opener()
        except ImportError:
            raise ValueError("Para fotos HEIC o HEIF instala pillow-heif o exporta una copia en JPG.") from None
    with Image.open(ruta) as imagen:
        if getattr(imagen, "is_animated", False):
            raise ValueError("Elige una foto fija.")
        imagen = ImageOps.exif_transpose(imagen)
        if "A" in imagen.getbands() or "transparency" in imagen.info:
            rgba = imagen.convert("RGBA")
            rgb = Image.new("RGB", rgba.size, "white")
            rgb.paste(rgba, mask=rgba.getchannel("A"))
        else:
            rgb = imagen.convert("RGB")
        rgb.info.clear()
        return rgb


def codificar(referencia, luminancia, formato):
    opciones = {"optimize": True, "subsampling": 2} if formato == "JPEG" else {"method": 4}
    archivo = io.BytesIO()
    referencia.save(archivo, format=formato, quality=CALIDAD, **opciones)
    contenido = archivo.getvalue()
    with Image.open(io.BytesIO(contenido)) as copia:
        similitud = structural_similarity(luminancia, np.asarray(copia.convert("L")), data_range=255)
    return contenido, float(similitud)


def medir_carpeta(carpeta, destino, piloto=False, archivo_objetos=None):
    archivos = sorted(p for p in carpeta.iterdir() if p.is_file() and p.suffix.lower() in EXTENSIONES)
    if not archivos:
        raise ValueError("Coloca tus fotos en la carpeta fotos. Ejemplos de nombres válidos: E01.jpg, T01.jpg y L01.jpg.")
    objetos = {}
    if archivo_objetos and archivo_objetos.is_file():
        with archivo_objetos.open(encoding="utf-8-sig", newline="") as fuente:
            lector = csv.DictReader(fuente)
            if not {"id_foto", "objeto"}.issubset(lector.fieldnames or []):
                raise ValueError("objetos.csv necesita las columnas id_foto y objeto.")
            for fila in lector:
                codigo = fila["id_foto"].strip().upper()
                if codigo in objetos:
                    raise ValueError(f"El código {codigo} aparece dos veces en objetos.csv.")
                objetos[codigo] = fila["objeto"].strip()
    codigos, huellas, registros = set(), set(), []
    destino.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destino.parent, suffix=".zip", delete=False) as temporal:
        ruta_temporal = Path(temporal.name)
    try:
        with zipfile.ZipFile(ruta_temporal, "w") as paquete:
            for ruta in archivos:
                codigo = ruta.stem.upper()
                nombre = re.fullmatch(r"([ETL])([0-9]{2})", codigo)
                if not nombre or int(nombre[2]) == 0:
                    raise ValueError(f"{ruta.name}: usa E01, T01 o L01 y numera del 01 al 99 en cada categoría.")
                if codigo in codigos:
                    raise ValueError(f"El código {codigo} está repetido.")
                codigos.add(codigo)
                try:
                    referencia = abrir_foto(ruta)
                except (OSError, ValueError) as error:
                    raise ValueError(f"{ruta.name}: {error}") from error
                huella = hashlib.sha256(referencia.tobytes()).hexdigest()
                identidad = (referencia.size, huella)
                if identidad in huellas:
                    raise ValueError(f"{ruta.name}: los mismos píxeles ya aparecen en otra foto. Revisa esta pareja de archivos.")
                huellas.add(identidad)
                ancho_origen, alto_origen = referencia.size
                objetivo = 800 if piloto else TAMANOS[(int(nombre[2]) - 1) % len(TAMANOS)]
                referencia.thumbnail((objetivo, objetivo), Image.Resampling.LANCZOS)
                if min(referencia.size) < 7:
                    raise ValueError(f"{ruta.name}: la referencia debe medir al menos 7 píxeles por lado para calcular SSIM.")
                luminancia = np.asarray(referencia.convert("L"))
                jpg, s_jpg = codificar(referencia, luminancia, "JPEG")
                webp, s_webp = codificar(referencia, luminancia, "WEBP")
                paquete.writestr(f"versiones/{codigo}.jpg", jpg)
                paquete.writestr(f"versiones/{codigo}.webp", webp)
                # Vincula la lectura manual a las dos versiones exactas que se evaluaron.
                par = hashlib.sha256(jpg + webp).hexdigest()[:20]
                registros.append(dict(id_foto=codigo, par=par, objeto=objetos.get(codigo) or codigo,
                                      categoria=CATEGORIAS[nombre[1]], extension_origen=ruta.suffix.lower(),
                                      ancho_origen=ancho_origen, alto_origen=alto_origen,
                                      objetivo_px=objetivo, ancho=referencia.width, alto=referencia.height,
                                      jpg_bytes=len(jpg), webp_bytes=len(webp), ssim_jpg=s_jpg, ssim_webp=s_webp))
            tabla = io.StringIO(newline="")
            escritor = csv.DictWriter(tabla, fieldnames=registros[0].keys())
            escritor.writeheader()
            escritor.writerows(registros)
            paquete.writestr("mediciones.csv", tabla.getvalue().encode("utf-8-sig"))
            protocolo = dict(fase="piloto" if piloto else "estudio", calidad_jpg=CALIDAD,
                             submuestreo_jpg="4:2:0", optimize_jpg=True,
                             calidad_webp=CALIDAD, metodo_webp=4, filtro="Lanczos", kB=1000,
                             ssim="luminancia de 8 bits, ventana uniforme de 7 x 7, rango 255",
                             pillow=PIL.__version__, libwebp=features.version("webp"), libjpeg=features.version("jpg"))
            paquete.writestr("metodo.json", json.dumps(protocolo, ensure_ascii=False, indent=2))
        os.replace(ruta_temporal, destino)
    finally:
        ruta_temporal.unlink(missing_ok=True)
    return len(registros)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fotos", type=Path, default=BASE / "fotos")
    parser.add_argument("--salida", type=Path, default=BASE / "estudio.zip")
    parser.add_argument("--piloto", action="store_true", help="Usa hasta 800 píxeles de lado largo en todas las fotos.")
    parser.add_argument("--objetos", type=Path, default=BASE / "objetos.csv", help="Nombres opcionales de los objetos.")
    args = parser.parse_args()
    try:
        total = medir_carpeta(args.fotos, args.salida, args.piloto, args.objetos)
    except (OSError, ValueError) as error:
        parser.exit(1, f"No se concluyó la medición. {error}\n")
    print(f"{total} fotos medidas. Archivo: {args.salida}")
