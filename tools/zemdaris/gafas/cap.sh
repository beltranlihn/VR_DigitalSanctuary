#!/bin/bash
cd "$(dirname "$0")"; export MSYS_NO_PATHCONV=1 SERIE=${SERIE:-2G97C5ZJ060218} M="$(cygpath -m "$TEMP")/gafas"; mkdir -p $M; R="$(cd ../../.. && pwd -W)"
# cap.sh NOMBRE : captura SOLO si ZEMDARIS esta en primer plano (si no, se veria la habitacion)
A="adb -s $SERIE"
$A shell pidof com.almadigital.zemdaris >/dev/null || { echo "app cerrada: sin captura"; exit 1; }
$A exec-out screencap -p > $M/$1.png
$A shell pidof com.almadigital.zemdaris >/dev/null || { rm $M/$1.png; exit 1; }
python -c "
import sys; from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); im.crop((0,0,im.width//2,im.height)).resize((1032,1104),Image.LANCZOS).save(sys.argv[2],quality=90)" $M/$1.png $M/$1.jpg
