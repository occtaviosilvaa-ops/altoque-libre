# Al Toque LIVIANA (Joel 05/12/2026): para que la use toda la empresa (~10.000 personas) sin registrarse y sin gastar nube.
# - Parte de la app real publicada (altoqueapp-35a.pages.dev, cuenta aparte), que es la que tiene el contenido al día.
# - Sin cuentas: cada uno guarda lo suyo en su dispositivo (turno, breaks, llamadas, Ready, Mi panel).
# - Precios, novedades, cumples, ciclo, frases, teams y marca se copian como ARCHIVOS FIJOS en /api/...:
#   Cloudflare Pages sirve archivos fijos gratis y sin límite (no hay funciones = no hay cupo diario).
# - Para actualizar precios o novedades: volver a correr publicar-liviana.ps1 (los líderes cargan en la app con cuentas).
# Uso: python -I armar-liviana.py <salida>
import os, re, sys, json, shutil, datetime, urllib.request

ORIGEN = 'https://altoqueapp-35a.pages.dev'  # cuenta aparte de Al Toque, 05/12/2026
API = ['precios', 'novedades', 'cumples', 'ciclo', 'frases', 'teams', 'marca', 'gracias']
ARCH = ['favicon.svg', 'favicon.ico', 'favicon-32.png', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'manifest.webmanifest', 'sw.js']
FUERA = ['cuenta', 'equipo', 'reportes', 'dueno', 'envivo', 'lideres']  # pantallas que necesitan cuentas o claves

def bajar(ruta):
    req = urllib.request.Request(ORIGEN + ruta + ('&' if '?' in ruta else '?') + 'x=' + str(datetime.datetime.now().timestamp()), headers={'User-Agent': 'armar-liviana'})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read()

out = sys.argv[1]
if os.path.isdir(out): shutil.rmtree(out)
os.makedirs(os.path.join(out, 'api'))
h = bajar('/').decode('utf-8')

def cambiar(a, b):
    global h
    assert h.count(a) == 1, ('no encontré exactamente una vez', a[:80], h.count(a))
    h = h.replace(a, b)

# 1) sin cuentas: el arranque de cuentas se corta igual que cuando se abre como archivo
cambiar('if (!ONLINE) return; /* abierta como archivo: sin cuentas */', 'if (!ONLINE || window.LIVIANA) return; /* sin cuentas: abierta como archivo o versión liviana */')
# 2) marca la versión antes de todos los scripts
cambiar('<meta charset="utf-8">', '<meta charset="utf-8">\n<script>window.LIVIANA = true;</script>')
# 3) al final: saca del menú lo que necesita cuentas y esconde los botones que mandan datos al servidor
fin = r"""<style id="livianaCss">#yoBtn,#llMenu~#yoBtn,[data-go="lideres"],[data-go="cuenta"],[data-go="equipo"],[data-go="reportes"],[data-go="dueno"],[data-go="envivo"],[data-frnew],#thx,.card:has(#cAdd){display:none!important}</style>
<script>
(function () {
  var FUERA = %s;
  if (window.MENU_GRUPOS) MENU_GRUPOS.forEach(function (g) { g[1] = g[1].filter(function (x) { return FUERA.indexOf(x[0]) < 0; }); });
  if (window.TILES) for (var i = TILES.length - 1; i >= 0; i--) if (FUERA.indexOf(TILES[i][1]) >= 0) TILES.splice(i, 1);
  var irOk = window.go; if (irOk) window.go = function (id, push) { return irOk(FUERA.indexOf(id) >= 0 ? 'home' : id, push); };
})();
</script>
""" % json.dumps(FUERA)
cambiar('</body>', fin + '</body>')
# 4) personalización gratis (Joel 05/12/2026): pide el nombre una vez y el inicio saluda por el nombre.
#    Todo queda en el dispositivo (localStorage 'at-yo'): no usa la nube.
SALUDO = r"""<style id="yoCss">
.yo-hola{margin:0 0 6px;font-weight:600;font-size:clamp(15px,2.2vw,18px);color:var(--muted)}
.yo-hola b{color:var(--fg)}.yo-hola button{all:unset;cursor:pointer;margin-left:6px;font-size:13px;color:var(--accent);opacity:.85}
#yoSheet{position:fixed;inset:0;z-index:9999;display:grid;place-items:center;padding:20px;background:rgba(0,0,0,.55);backdrop-filter:blur(6px);animation:yoF .25s ease}
#yoSheet .yo-c{width:min(420px,100%);background:var(--surface);color:var(--fg);border:1px solid var(--line);border-radius:22px;padding:26px 22px 20px;text-align:center;box-shadow:0 24px 60px rgba(0,0,0,.45);animation:yoP .35s cubic-bezier(.2,1.3,.4,1)}
#yoSheet .yo-e{font-size:46px;line-height:1;display:inline-block;animation:yoW 1.4s ease .3s 2}
#yoSheet h2{margin:12px 0 6px;font-size:22px}#yoSheet p{margin:0 0 16px;color:var(--muted);font-size:14px}
#yoSheet input{width:100%;box-sizing:border-box;font-size:16px;padding:13px 14px;border-radius:14px;border:1px solid var(--line);background:var(--bg);color:var(--fg);outline:none;text-align:center}
#yoSheet input:focus{border-color:var(--accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 30%,transparent)}
#yoSheet .yo-b{display:flex;gap:10px;margin-top:14px}#yoSheet .yo-b button{flex:1;padding:12px;border-radius:14px;font-weight:700;font-size:15px;cursor:pointer;border:1px solid var(--line);background:transparent;color:var(--muted)}
#yoSheet .yo-b .yo-ok{background:var(--accent);color:#06121d;border-color:var(--accent)}
@keyframes yoF{from{opacity:0}}@keyframes yoP{from{opacity:0;transform:translateY(18px) scale(.94)}}@keyframes yoW{0%,100%{transform:rotate(0)}25%{transform:rotate(18deg)}75%{transform:rotate(-12deg)}}
@media (prefers-reduced-motion:reduce){#yoSheet,#yoSheet .yo-c,#yoSheet .yo-e{animation:none}}
</style>
<script>
(function () {
  function hola() { var h = new Date().getHours(); return h < 6 ? 'Buenas noches' : h < 13 ? 'Buen día' : h < 20 ? 'Buenas tardes' : 'Buenas noches'; }
  var homeAnt = V.home;
  V.home = function () {
    var h = homeAnt.apply(this, arguments), yo = LS.get('yo', '');
    if (!yo) return h;
    return h.replace('<h1>Cada llamado', '<p class="yo-hola">' + hola() + ', <b>' + esc(yo) + '</b> 👋<button type="button" data-yo-cambiar title="Cambiar nombre">✏️</button></p><h1>Cada llamado');
  };
  var abierta = false;
  function pedir(desdeAjuste) {
    if (abierta) return; abierta = true;
    var o = document.createElement('div'); o.id = 'yoSheet'; o.setAttribute('role', 'dialog'); o.setAttribute('aria-modal', 'true');
    o.innerHTML = '<div class="yo-c"><span class="yo-e">👋</span><h2>¿Cómo te llamás?</h2><p>Así te saludamos cada vez que entrás. Queda guardado solo en este dispositivo.</p><input id="yoIn" maxlength="30" autocomplete="given-name" placeholder="Ej: Sofi" value="' + esc(LS.get('yo', '')) + '"><div class="yo-b"><button type="button" class="yo-no">' + (desdeAjuste ? 'Cancelar' : 'Ahora no') + '</button><button type="button" class="yo-ok">Listo</button></div></div>';
    document.body.appendChild(o);
    var inp = o.querySelector('#yoIn'); setTimeout(function () { inp.focus(); }, 120);
    function cerrar() { o.remove(); abierta = false; LS.set('yoPreg', 1); if (typeof cur !== 'undefined' && cur === 'home') go('home', false); }
    function ok() { var n = inp.value.trim().slice(0, 30); if (!n) { inp.focus(); return; } LS.set('yo', n); cerrar(); try { toast('👋 ¡' + hola() + ', ' + n + '!'); } catch (e) {} }
    o.querySelector('.yo-ok').onclick = ok; o.querySelector('.yo-no').onclick = cerrar;
    inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') ok(); if (e.key === 'Escape') cerrar(); });
  }
  document.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('[data-yo-cambiar]')) pedir(true); });
  function falta() { return !LS.get('yo', '') && !LS.get('yoPreg', 0); }
  var tourAnt = window.tour;
  if (typeof tourAnt === 'function') tour = function () { var a = arguments, t = this; if (!falta() && !abierta) return tourAnt.apply(t, a); var w = setInterval(function () { if (!falta() && !abierta) { clearInterval(w); tourAnt.apply(t, a); } }, 800); };
  var n = 0, w = setInterval(function () {
    if (++n > 600 || !falta()) return clearInterval(w);
    if (LS.get('onb', 0) && !document.querySelector('#onb,#cmbM,#nyIntro,#fxSplash,#tourOv')) { clearInterval(w); setTimeout(pedir, 500); }
  }, 1000);
})();
</script>
"""
cambiar('</body>', SALUDO + '</body>')
b = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
h = re.sub(r'<meta name="build" content="\d+">', '<meta name="build" content="%s">' % b, h)

w = lambda n, t, modo='w': open(os.path.join(out, n), modo, **({'encoding': 'utf-8', 'newline': '\n'} if modo == 'w' else {})).write(t)
w('index.html', h)
w('version.json', json.dumps({'build': b}))
for n in API:
    d = bajar('/api/' + n); json.loads(d)  # que sea JSON válido
    w(os.path.join('api', n), d, 'wb')
# 5) ¡Cobramos! para toda la empresa: archivo fijo /api/cobro con el aviso del mes.
#    Lo da /api/cobro-publico de la app con cuentas (sin sesión), así esto corre también en GitHub Actions.
w(os.path.join('api', 'cobro'), bajar('/api/cobro-publico'), 'wb')
for n in ARCH:
    try: w(n, bajar('/' + n), 'wb')
    except Exception as e: print('   (sin', n, e, ')')
w('_headers', '/version.json\n  Cache-Control: no-store\n/\n  Cache-Control: no-cache\n/index.html\n  Cache-Control: no-cache\n/sw.js\n  Cache-Control: no-cache\n/api/*\n  Cache-Control: no-cache\n  Content-Type: application/json; charset=utf-8\n')
# 6) huella del contenido (sin el sello de build): GitHub publica solo si cambió algo
if os.environ.get('HUELLA'):
    import hashlib
    hs = hashlib.sha256(re.sub(r'<meta name="build" content="\d+">', '', h).encode('utf-8'))
    for n in sorted(API + ['cobro']): hs.update(open(os.path.join(out, 'api', n), 'rb').read())
    open(os.environ['HUELLA'], 'w').write(hs.hexdigest())
print('OK liviana armada en', out, '- version', b, '-', len(h), 'caracteres')
