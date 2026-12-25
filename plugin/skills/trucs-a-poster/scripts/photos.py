#!/usr/bin/env python3
"""Photos de l'aperçu Instagram du carnet « Trucs à poster ».

Usage : python3 photos.py message.txt dossier_sortie

message.txt = le message copié depuis le carnet (bouton « Copier le message ») :
  une ligne « profil : https://… » et une ligne « CODE : https://… » par post.
Crée dans dossier_sortie :
  img/ig/profil.jpg, img/ig/CODE.jpg (vignettes de 240 px de large)
  ig.json  {"maj": "AAAA-MM-JJ", "pic": "img/ig/profil.jpg", "posts": {"CODE": "img/ig/CODE.jpg"}}
Ces fichiers se publient à côté de index.html, sur le même artifact (sans toucher au reste).
"""
import sys, os, re, io, json, datetime, urllib.request

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
OK_HOSTS = ('cdninstagram.com', 'fbcdn.net')


def lignes(path):
    out = []
    for line in open(path, encoding='utf-8'):
        m = re.match(r'\s*([A-Za-z0-9_-]+)\s*:\s*(https://\S+)\s*$', line)
        if not m:
            continue
        host = re.sub(r'^https://([^/]+)/.*$', r'\1', m.group(2))
        if not host.endswith(OK_HOSTS):
            continue
        out.append((m.group(1), m.group(2)))
    return out


def vignette(data):
    from PIL import Image
    im = Image.open(io.BytesIO(data)).convert('RGB')
    im.thumbnail((240, 427))
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=72)
    return b.getvalue()


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    src, dst = sys.argv[1], sys.argv[2]
    todo = lignes(src)
    if not todo:
        sys.exit("ECHEC : aucun lien d'image Instagram dans le message.")
    os.makedirs(os.path.join(dst, 'img', 'ig'), exist_ok=True)
    res = {'maj': datetime.date.today().isoformat(), 'pic': '', 'posts': {}}
    rates = []
    for code, url in todo:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            data = urllib.request.urlopen(req, timeout=20).read(8_000_000)
            jpg = vignette(data)
        except Exception as e:
            rates.append(code + ' (' + type(e).__name__ + ')')
            continue
        name = 'img/ig/' + code + '.jpg'
        open(os.path.join(dst, name), 'wb').write(jpg)
        if code == 'profil':
            res['pic'] = name
        else:
            res['posts'][code] = name
    json.dump(res, open(os.path.join(dst, 'ig.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(json.dumps({'images': len(res['posts']) + (1 if res['pic'] else 0), 'ratees': rates,
                      'fichiers': ['ig.json'] + ([res['pic']] if res['pic'] else []) + list(res['posts'].values())},
                     ensure_ascii=False))
    if not res['pic'] and not res['posts']:
        sys.exit("ECHEC : aucune image téléchargée. Internet est sans doute fermé aux images d'Instagram (voir « Autoriser les images d'Instagram »).")


if __name__ == '__main__':
    main()
