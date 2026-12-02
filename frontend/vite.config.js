import { createHash } from "node:crypto";
import { readFileSync, readdirSync } from "node:fs";
import { defineConfig } from "vite";

// The page talks to the Python backend. In dev, Vite forwards /api to it.
const backend = `http://127.0.0.1:${process.env.SAFEBOARD_PORT || process.env.PANO_PORT || 3195}`;

// Writes dist/sw.js from src/shell/sw.js. The version changes with every new build,
// so the new service worker deletes the caches of the old one.
function serviceWorker() {
  const source = new URL("./src/shell/sw.js", import.meta.url);
  const icons = readdirSync(new URL("./public/icons/", import.meta.url)).filter((f) => f.endsWith(".png")).map((f) => `/icons/${f}`);
  return {
    name: "safeboard-service-worker",
    apply: "build",
    enforce: "post",
    generateBundle(_, bundle) {
      const built = Object.keys(bundle).filter((f) => f !== "index.html" && !f.endsWith(".map")).map((f) => `/${f}`);
      const precache = ["/", "/manifest.webmanifest", "/font.woff2", ...icons, ...built].sort();
      const template = readFileSync(source, "utf8");
      const index = bundle["index.html"];
      const version = createHash("sha256")
        .update(template)
        .update(precache.join("\n"))
        .update(index && index.type === "asset" ? String(index.source) : "")
        .update(readFileSync(new URL("./public/manifest.webmanifest", import.meta.url)))
        .digest("hex")
        .slice(0, 12);
      this.emitFile({
        type: "asset",
        fileName: "sw.js",
        source: template.replace("__SB_VERSION__", version).replace("__SB_PRECACHE__", JSON.stringify(precache)),
      });
    },
  };
}

export default defineConfig({
  plugins: [serviceWorker()],
  server: { host: "127.0.0.1", proxy: { "/api": backend } },
  build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0 },
});
