#!/usr/bin/env python3
"""Optimise les visuels fournis -> app/assets/*.webp (fonds sombres, légers).
Usage : python3 -I tools/prepare_images.py <dossier_sources>   (noms : voir MAP)"""
import sys, pathlib
from PIL import Image, ImageOps
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).resolve().parent.parent / "app/assets"; out.mkdir(parents=True, exist_ok=True)
# nom -> (fichier source, largeur max, mode)   mode: keep | inv (gris inversé : blanc->noir, pour schémas/logos sur fond blanc) | gray
MAP = {"robot":("robot.jpg",800,"keep",62),"parts":("parts.jpg",1200,"inv",70),"antenna":("antenna.jpg",500,"inv",70),"jcer":("jcer.png",560,"inv",65),
 "xray":("xray.webp",800,"keep",62),"supper":("supper.webp",1200,"keep",62),"pointing":("pointing.webp",700,"keep",62),"copyleft":("copyleft.png",700,"keep",62),
 "triptych":("triptych.webp",1200,"keep",62),"ram":("ram.jpg",1200,"keep",58),"esa":("esa.png",500,"inv",70),"campus":("campus.png",500,"gray",65),
 "french":("french.jpg",500,"inv",70),"hires":("hires.webp",700,"keep",65),"blueprint":("blueprint.jpg",1200,"keep",62)}
tot = 0; dims = {}
for k, (f, w, mode, q) in MAP.items():
    im = Image.open(src/f); im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA", "P"):
        bg = Image.new("RGB", im.size, (255, 255, 255)); im = im.convert("RGBA"); bg.paste(im, mask=im.split()[3]); im = bg
    im = im.convert("RGB")
    if im.width > w: im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS)
    if mode == "inv": im = ImageOps.invert(im.convert("L")).convert("RGB")
    elif mode == "gray": im = im.convert("L").convert("RGB")
    dims[k] = round(im.width/im.height, 4)
    p = out/f"{k}.webp"; im.save(p, "WEBP", quality=q, method=6); tot += p.stat().st_size
    print(f"{k:9} {im.width}x{im.height} {p.stat().st_size//1024:4d} Ko")
import json; (out/"dims.json").write_text(json.dumps(dims)); print(f"total {tot//1024} Ko")
