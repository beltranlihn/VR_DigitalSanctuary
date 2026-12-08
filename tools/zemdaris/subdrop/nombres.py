# nombres.py: que sonidos nombra cada nivel o Blueprint de ZEMDARIS (tabla de nombres del paquete en disco, sin abrir Unreal) y que guarda cada SoundWave sin .wav
import glob, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'VR_Test'))
K = re.compile(rb'(?:/Game|/SC_\w+)/[A-Za-z0-9_/]*(?:Audio|Sound|UserTool|SFX|Objetos)/[A-Za-z0-9_\-]+')
for f in sorted(glob.glob('Content/Zemdaris/Maps/L_Zem_*.umap') + glob.glob('Content/Zemdaris/Blueprints/*.uasset')):
    d = open(f, 'rb').read(); s = sorted({x.decode().split('/')[-1] for x in K.findall(d) if not x.split(b'/')[-1].startswith(b'VO')})
    bp = sorted({x.decode() for x in re.findall(rb'BP_(?:UserTool|DrawPalette|ResultsArt|BreathStage)\w*_SC_C\b', d)})
    print(os.path.basename(f), s, bp)
for f in glob.glob('Plugins/SC_Base/Content/Audio/*.uasset') + ['Content/SoulCharger/Shared/UserTool/Tomado.uasset']:
    d = open(f, 'rb').read(); print(os.path.basename(f), len(d), 'RIFF', d.find(b'RIFF'), 'fLaC', d.find(b'fLaC'), 'OggS', d.find(b'OggS'), 'UE5', d.find(b'\xb7\x75\x6d\x63'))
