# Vérifie liens, fichiers et ancres du site. Usage : python outils/verifier-liens.py (depuis la racine du site)
# Lancé automatiquement avant chaque « git push » (hook .git/hooks/pre-push) : un lien cassé bloque l'envoi.
import re, glob, os, sys, fnmatch, html as H, unicodedata, urllib.parse as u
pages = {f: open(f, encoding='utf-8').read() for f in glob.glob('*.html')}
js = open('script.js', encoding='utf-8').read()
css = open('style.css', encoding='utf-8').read()
# .vercelignore : un fichier utilisé par le site mais exclu de la publication serait absent en ligne
motifs = [l.strip() for l in open('.vercelignore', encoding='utf-8') if l.strip() and not l.startswith('#')]
def exclu(chemin):
    segs = chemin.split('/')
    for m in motifs:
        n = m.strip('/')
        if m.startswith('/') or '/' in n:  # motif ancré à la racine
            if fnmatch.fnmatch(chemin, n) or chemin.startswith(n + '/'): return m
        elif any(fnmatch.fnmatch(seg, n) for seg in segs): return m  # sans « / » : n'importe quel niveau
    return None
def verifier(origine, chemin):
    c = u.unquote(chemin)
    if not os.path.exists(c): bad.add((origine, chemin))
    elif exclu(c): bad.add((origine, chemin + ' (exclu de Vercel par « ' + exclu(c) + ' »)'))
def slug(t):
    t = re.sub(r'[\u0300-\u036f]', '', unicodedata.normalize('NFD', t)).lower()
    return 'projet-' + re.sub(r'^-+|-+$', '', re.sub(r'[^a-z0-9]+', '-', t))
def ids(src):
    r, vus = set(re.findall(r'id="([^"]+)"', src)), {}
    # même règle que idsProjets() dans script.js : toute carte de classe « projet » (projet-clic compris),
    # id écrit à la main s'il existe, sinon id tiré du titre
    for attrs, t in re.findall(r'<article class="(?:[^"]*\s)?projet(?:\s[^"]*)?"([^>]*)>.*?<h3[^>]*>(.*?)</h3>', src, re.S):
        m = re.search(r'\bid="([^"]+)"', attrs)
        s = m.group(1) if m else slug(H.unescape(re.sub('<[^>]+>', '', t)).strip())
        if s in vus: vus[s] += 1; s += '-%d' % vus[s]
        else: vus[s] = 1
        r.add(s)
    return r
I = {f: ids(s) for f, s in pages.items()}
bad = set()
for f, s in {**pages, 'script.js': js}.items():
    # data-fiches="page.html#projet-a page.html#projet-b" : chaque fiche de la liste est vérifiée
    fiches = [re.match(r'([\w\-]+\.html)(#[\w\-]+)?$', h) for v in re.findall(r'data-fiches="([^"]*)"', s) for h in v.split()] if f.endswith('.html') else []
    for p, a in re.findall(r'["\']([\w\-]+\.html)(#[\w\-]+)?["\']', s) + [m.groups('') for m in fiches if m]:
        if not os.path.exists(p): bad.add((f, p))
        elif a and a[1:] not in I[p]: bad.add((f, p + a))
    for m in re.findall(r'(?:src|href|data-zoom)="([^"#?]+)', s):
        if "'" in m: continue  # chaîne construite dans script.js (ex. a[href="' + href + '"]), pas un lien
        if m.startswith(('http', 'mailto', 'tel', 'data:')): continue
        if f'<!--' in s.split(m)[0].rsplit('\n', 1)[-1]: continue  # lien dans un commentaire
        verifier(f, m)
# fichiers appelés par le CSS (polices, images)
for m in re.findall(r'url\(\s*["\']?([^"\')]+)', css):
    if not m.startswith(('data:', 'http', '#')): verifier('style.css', m)
# chaque page doit être dans le plan du site de Google et dans script.js (plan du pied de page, onglets)
carte = open('sitemap.xml', encoding='utf-8').read()
for f in pages:
    if f == '404.html' or f.startswith('google'): continue
    if ('vercel.app/' + ('' if f == 'index.html' else f) + '</loc>') not in carte: bad.add(('sitemap.xml', f + ' (page oubliée)'))
    if f != 'mentions-legales.html' and ("'" + f) not in js: bad.add(('script.js', f + ' (page oubliée : ONGLETS ou plan du site)'))
for b in sorted(bad): print('CASSÉ', *b)
print('Aucun problème.' if not bad else f'{len(bad)} problème(s).')
sys.exit(1 if bad else 0)
