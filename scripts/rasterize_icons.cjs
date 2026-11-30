// Transforme des icônes simple-icons en grilles pixel 20x20 (scripts/icons.json).
//
// Usage (une seule fois, ou quand tu ajoutes une icône) :
//   npm i simple-icons playwright
//   node scripts/rasterize_icons.cjs
//
// Pour ajouter un outil, ajoute son "slug" simple-icons dans SLUGS
// (https://simpleicons.org), relance le script, puis relance generate_assets.py.

const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");
const si = require("simple-icons");

const SLUGS = [
  "python", "javascript", "typescript", "php", "c", "html5", "css3", "react", "nodedotjs", "vite",
  "blender", "figma", "unity", "mongodb", "sqlite", "postgresql",
  "git", "github", "jira", "linear", "linkedin", "xampp", "docker",
];
const N = 20; // taille de la grille
const SS = 8; // sur-échantillonnage pour lisser avant seuillage
const THRESH = { postgresql: 0.25, sqlite: 0.4 }; // seuil plus bas pour épaissir les traits fins

(async () => {
  const icons = SLUGS.map((slug) => {
    const icon = Object.values(si).find((i) => i && i.slug === slug);
    if (!icon) throw new Error(`Icône introuvable : ${slug}`);
    return { slug, path: icon.path };
  });

  const browser = await chromium.launch();
  const page = await browser.newPage();
  const result = await page.evaluate(
    ({ icons, N, SS, THRESH }) => {
      const out = {};
      for (const { slug, path } of icons) {
        const p = new Path2D(path);
        // 1) boîte englobante de l'icône sur un canvas 24x24 sur-échantillonné
        const big = 24 * SS;
        let c = document.createElement("canvas");
        c.width = c.height = big;
        let ctx = c.getContext("2d");
        ctx.scale(SS, SS);
        ctx.fill(p);
        let d = ctx.getImageData(0, 0, big, big).data;
        let x0 = big, y0 = big, x1 = 0, y1 = 0;
        for (let y = 0; y < big; y++)
          for (let x = 0; x < big; x++)
            if (d[(y * big + x) * 4 + 3] > 127) {
              x0 = Math.min(x0, x); x1 = Math.max(x1, x);
              y0 = Math.min(y0, y); y1 = Math.max(y1, y);
            }
        const bw = (x1 - x0 + 1) / SS, bh = (y1 - y0 + 1) / SS;
        // 2) on recadre pour remplir la grille (1 case de marge) et on seuille
        const size = N * SS;
        const k = ((N - 2) * SS) / (Math.max(bw, bh) * SS);
        c = document.createElement("canvas");
        c.width = c.height = size;
        ctx = c.getContext("2d");
        const tx = (size - bw * SS * k) / 2 - (x0 / SS) * SS * k;
        const ty = (size - bh * SS * k) / 2 - (y0 / SS) * SS * k;
        ctx.setTransform(SS * k, 0, 0, SS * k, tx, ty);
        ctx.fill(p);
        d = ctx.getImageData(0, 0, size, size).data;
        const rows = [];
        for (let gy = 0; gy < N; gy++) {
          let row = "";
          for (let gx = 0; gx < N; gx++) {
            let sum = 0;
            for (let y = 0; y < SS; y++)
              for (let x = 0; x < SS; x++)
                sum += d[((gy * SS + y) * size + gx * SS + x) * 4 + 3];
            row += sum / (SS * SS * 255) >= (THRESH[slug] ?? 0.5) ? "#" : ".";
          }
          rows.push(row);
        }
        out[slug] = rows;
      }
      return out;
    },
    { icons, N, SS, THRESH }
  );
  await browser.close();

  const file = path.join(__dirname, "icons.json");
  fs.writeFileSync(file, JSON.stringify(result, null, 1) + "\n");
  console.log(`OK, ${Object.keys(result).length} icônes écrites dans ${file}`);
})();
