// Renders de las escenas de build/vistas.json -> 1_DISENO_3D/imagenes/
// Requiere: npm install three@0.160.0 playwright   (y antes: python3 escenas.py)
// Uso: node render.mjs
import http from 'http';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { chromium } from 'playwright';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const BUILD = path.join(AQUI, 'build');
const SALIDA = path.join(AQUI, '..', '..', 'imagenes');
const THREE = path.join(AQUI, 'node_modules', 'three');

const PAGINA = `<!doctype html><html><head><meta charset="utf-8">
<style>html,body{margin:0;background:#fff}#w{position:relative}canvas{display:block}#o{position:absolute;left:0;top:0}</style>
<script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
</head><body><div id="w"></div>
<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
window.renderVista = async (v) => {
  const [W, H] = v.size;
  const w = document.getElementById('w'); w.innerHTML = '';
  const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  r.setPixelRatio(1); r.setSize(W, H); r.setClearColor(0xffffff, 1);
  r.outputColorSpace = THREE.SRGBColorSpace;
  w.appendChild(r.domElement);
  const sc = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(v.fov, W / H, 1, 5000);
  cam.up.set(0, 0, 1); cam.position.set(...v.cam); cam.lookAt(...v.target);
  sc.add(new THREE.HemisphereLight(0xffffff, 0x8a8a8a, 1.6));
  const d1 = new THREE.DirectionalLight(0xffffff, 1.7); d1.position.set(-150, -260, 400); sc.add(d1);
  const d2 = new THREE.DirectionalLight(0xffffff, 0.6); d2.position.set(300, 200, 150); sc.add(d2);
  const d3 = new THREE.DirectionalLight(0xffffff, 0.35); d3.position.set(0, 100, -300); sc.add(d3);
  const g = await new GLTFLoader().loadAsync('/build/' + v.glb);
  const raiz = g.scene;
  raiz.traverse(o => {
    if (o.isMesh) {
      o.material.side = THREE.DoubleSide;
      if (o.material.transparent) o.material.depthWrite = false;
      const e = new THREE.LineSegments(new THREE.EdgesGeometry(o.geometry, 28),
        new THREE.LineBasicMaterial({ color: 0x111111, transparent: true, opacity: o.material.transparent ? 0.25 : 0.55 }));
      o.add(e);
    }
  });
  sc.add(raiz);
  r.render(sc, cam);
  // etiquetas
  const o = document.createElement('canvas'); o.id = 'o'; o.width = W; o.height = H; w.appendChild(o);
  const c = o.getContext('2d');
  c.font = '500 19px "DejaVu Sans", sans-serif';
  const pts = v.labels.map(([t, p]) => {
    const q = new THREE.Vector3(...p).project(cam);
    return { t, x: (q.x + 1) / 2 * W, y: (1 - q.y) / 2 * H };
  });
  const cx = W / 2, cy = H / 2, cajas = [];
  for (const p of pts) {
    let dx = p.x - cx, dy = p.y - cy; const n = Math.hypot(dx, dy) || 1; dx /= n; dy /= n;
    const tw = c.measureText(p.t).width + 16, th = 30;
    let lx = p.x + dx * 90 + (dx >= 0 ? 10 : -10 - tw), ly = p.y + dy * 70 - th / 2;
    lx = Math.max(8, Math.min(W - tw - 8, lx)); ly = Math.max(8, Math.min(H - th - 8, ly));
    for (let it = 0; it < 60; it++) {
      const ch = cajas.find(b => lx < b.x + b.w + 6 && lx + tw + 6 > b.x && ly < b.y + b.h + 6 && ly + th + 6 > b.y);
      if (!ch) break;
      ly += (ly + th / 2 >= ch.y + ch.h / 2 ? 1 : -1) * 12;
      ly = Math.max(8, Math.min(H - th - 8, ly));
    }
    cajas.push({ x: lx, y: ly, w: tw, h: th, p });
  }
  for (const b of cajas) {
    const ax = Math.max(b.x, Math.min(b.x + b.w, b.p.x)), ay = Math.max(b.y, Math.min(b.y + b.h, b.p.y));
    c.strokeStyle = '#c0141c'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(b.p.x, b.p.y); c.lineTo(ax, ay); c.stroke();
    c.fillStyle = '#c0141c'; c.beginPath(); c.arc(b.p.x, b.p.y, 4, 0, 7); c.fill();
  }
  for (const b of cajas) {
    c.fillStyle = 'rgba(255,255,255,0.95)'; c.fillRect(b.x, b.y, b.w, b.h);
    c.strokeStyle = '#333'; c.lineWidth = 1; c.strokeRect(b.x + .5, b.y + .5, b.w - 1, b.h - 1);
    c.fillStyle = '#111'; c.fillText(b.p.t, b.x + 8, b.y + 21);
  }
  return true;
};
window.listo = true;
</script></body></html>`;

const tipos = { '.js': 'text/javascript', '.glb': 'model/gltf-binary', '.html': 'text/html', '.json': 'application/json' };
const srv = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  let f = null;
  if (u === '/' || u === '/index.html') { res.writeHead(200, { 'Content-Type': 'text/html' }); return res.end(PAGINA); }
  if (u.startsWith('/three/')) f = path.join(THREE, u.slice(7));
  if (u.startsWith('/build/')) f = path.join(BUILD, u.slice(7));
  if (!f || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': tipos[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
});
await new Promise(r => srv.listen(8765, r));
const vistas = JSON.parse(fs.readFileSync(path.join(BUILD, 'vistas.json'), 'utf8'));
const solo = process.argv.slice(2);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 1900, height: 1500 } });
p.on('console', m => { if (m.type() === 'error') console.log('consola:', m.text()); });
await p.goto('http://localhost:8765/');
await p.waitForFunction(() => window.listo);
fs.mkdirSync(SALIDA, { recursive: true });
const destino = v => v.out.startsWith('panel_') ? path.join(BUILD, v.out) : path.join(SALIDA, v.out);
for (const v of vistas) {
  if (solo.length && !solo.some(s => v.out.includes(s))) continue;
  await p.setViewportSize({ width: v.size[0], height: v.size[1] });
  await p.evaluate(vv => window.renderVista(vv), v);
  await p.locator('#w').screenshot({ path: destino(v) });
  console.log('ok', v.out);
}
await b.close(); srv.close();
