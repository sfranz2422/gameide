/**
 * What a student's first play of a showcase game downloads: every picture, sound and font
 * in it (2026-12-09). Render's outgoing bandwidth is shared with PyIDE and has a monthly
 * limit, and the classes' favourite games were most of it: Gemini's paintings kept as PNG
 * made Thin Air 8 MB, Gloomwick 14 and Clockwork Rivet 20 for every new player. Built
 * with `SMALL_PICTURES` (showcase/build.py small_picture) they're a fraction of that, and
 * this keeps them there: a game switched back to PNG, or a new big picture saved badly,
 * fails here before an Update sends it to every student.
 *
 * Runs on each game's built zip (python3 showcase/<game>/build.py); a game not built is skipped.
 */
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { unzipSync } from "fflate";
import { describe, expect, it } from "vitest";

const SHOWCASE = resolve(__dirname, "../../../showcase");

/** Each game's budget in MB, a little over what it downloads now. */
const BUDGETS: [game: string, zip: string, mb: number][] = [
  ["thinair", "ThinAir.zip", 1.2],
  ["gloom", "Gloomwick.zip", 3.5],
  ["rivet", "ClockworkRivet.zip", 7],
  ["kingdom", "Highmoor.zip", 4.5],
  ["farm", "Farm.zip", 4.7],
  ["alchemy", "Alchemy.zip", 1.6],
  ["lemon", "Lemon.zip", 3.4],
  ["rpg", "Hollowmere.zip", 2.1],
  ["adventure", "Duskbell.zip", 3.2],
  ["rattletrap", "Rattletrap.zip", 1.9],
  ["wickjack", "Wickjack.zip", 2.8],
  ["candlemate", "Candlemate.zip", 2.5],     // phase 2 brought the Peddler, the camp, 20 relics and 8 rites; phase 3 omens, scars and five Wardens
  ["counterpoint", "Counterpoint.zip", 4.2],  // 138 Gemini pictures (24 places at 60-110 KB), lossy, judged by what shows at 33 dB (SEEN_QUALITIES, SEEN_DB)
];

describe("showcase downloads", () => {
  for (const [game, zip, mb] of BUDGETS) {
    const path = resolve(SHOWCASE, game, "out", zip);
    it.skipIf(!existsSync(path))(`a first play downloads at most its budget: ${game}`, () => {
      const files = unzipSync(readFileSync(path));
      let bytes = 0;
      let png = 0;
      for (const [name, data] of Object.entries(files)) {
        if (!name.startsWith("assets/") || name === "assets/index.json") continue;
        bytes += data.length;
        if (name.endsWith(".png")) png += data.length;
      }
      expect(bytes / 1e6, `${game}: ${(png / 1e6).toFixed(1)} MB of it is PNG`).toBeLessThanOrEqual(mb);
    });
  }
});
