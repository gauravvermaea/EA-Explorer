// Builds the clickable demo: EA Explorer's own screens (services/web/src) with the demo's API in the browser.
// node demo/build.mjs [out folder]   (from services/web after npm ci; the out folder is EA-Explorer-UI beside this repository
// unless given; work/build-demo.ps1 runs it in Docker). D1329.
import * as esbuild from "esbuild";
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join, basename } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
const here = dirname(fileURLToPath(import.meta.url));
const out = process.argv[2] || join(here, "..", "..", "..", "..", "EA-Explorer-UI");
mkdirSync(out, { recursive: true });
const require = createRequire(join(here, "..", "package.json"));
const stubs = {
  name: "demo-stubs",
  setup(b) {
    b.onResolve({ filter: /^keycloak-js$/ }, () => ({ path: join(here, "stubs/keycloak.js") }));
    b.onResolve({ filter: /^@xterm\/(xterm|addon-fit)$/ }, () => ({ path: join(here, "stubs/xterm.js") }));
    b.onResolve({ filter: /^@xterm\/xterm\/css\/xterm\.css$/ }, () => ({ path: join(here, "stubs/empty.css") }));
    // ELK lays diagrams out in one thread here: a page opened from a file may not start a worker
    b.onResolve({ filter: /^elkjs\/lib\/elk-api\.js$/ }, () => ({ path: require.resolve("elkjs/lib/elk.bundled.js") }));
    b.onResolve({ filter: /\?url$/ }, (a) => ({ path: a.path, namespace: "url" }));
    b.onLoad({ filter: /.*/, namespace: "url" }, () => ({ contents: "export default undefined;", loader: "js" }));
  },
};
await esbuild.build({
  entryPoints: { app: join(here, "entry.jsx") }, bundle: true, outdir: out, format: "iife", splitting: false,
  jsx: "automatic", loader: { ".js": "jsx", ".svg": "dataurl", ".png": "dataurl" }, minify: process.env.DEMO_MIN !== "0", target: "es2020",
  nodePaths: process.env.NODE_PATH ? [process.env.NODE_PATH] : [], plugins: [stubs], logLevel: "warning",
  define: { "process.env.NODE_ENV": '"production"' },
});
copyFileSync(join(here, "index.html"), join(out, "index.html"));
copyFileSync(join(here, "..", "public", "favicon.svg"), join(out, "favicon.svg"));
console.log("built", out);
