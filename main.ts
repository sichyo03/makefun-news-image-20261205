// News Image 5 Dec 2026 — entry program.
// The front page is drawn ahead of time by draw_frontpage.py and kept
// beside this file as entry.png; this program copies it to the output
// directory the grader reads. No network, no dependencies.
// (48 stories, 12 regions, 13 drawn scenes — see stories.md.)
import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const picture = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

if (!existsSync(picture)) {
  console.error(`entry.png not found beside main.ts (looked in ${here})`);
  process.exit(1);
}
const size = statSync(picture).size;
if (size > 1048576) {
  console.error(`entry.png is ${size} bytes, past the 1 MiB gate limit`);
  process.exit(1);
}
mkdirSync(outDir, { recursive: true });
copyFileSync(picture, target);
console.log(`copied entry.png (${size} bytes) to ${target}`);
