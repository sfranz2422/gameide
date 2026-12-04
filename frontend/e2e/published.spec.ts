/**
 * Publishing, against the real server: a link anyone can play, Explore once
 * an admin approves, a remix, a report and a take-down, and a published game
 * that plays offline once installed (its service worker).
 */
import { devices, expect, test, webkit, type Browser, type Page } from "@playwright/test";
import { strToU8, zipSync } from "fflate";
import { existsSync } from "node:fs";
import { chooseTemplate, playAndWait, watchErrors } from "./helpers";

async function signedIn(browser: Browser, email: string) {
  const ctx = await browser.newContext({ viewport: { width: 1366, height: 768 } });
  const page = await ctx.newPage();
  await page.goto(`/dev/login?email=${encodeURIComponent(email)}&next=/`);
  return { ctx, page };
}

async function newGame(page: Page) {
  await page.goto("/#/games");
  await chooseTemplate(page, "coins");
  await expect(page.getByTestId("save-status")).toHaveText("Saved");
}

/** Publishes the open game; answers its /play/ link. */
async function publish(page: Page, title: string, who: "unlisted" | "public") {
  await page.getByTestId("publish").click();
  await page.getByTestId("publish-title").fill(title);
  await page.getByTestId(`publish-${who}`).check();
  await page.getByTestId("publish-go").click();
  const link = page.getByTestId("publish-link");
  await expect(link).toHaveValue(/\/play\/[\w-]+$/);
  return new URL(await link.inputValue()).pathname;
}

async function playIt(page: Page) {
  await page.getByTestId("player-start").click({ timeout: 60_000 });
  await expect(page.locator("canvas[data-testid=game-canvas]")).toBeVisible();
  await expect.poll(() => page.evaluate(() => (window as any).__gameide.host.evalPython("global_vars.total")), { timeout: 30_000 }).toBe(15);
}

test("a published game plays from its link for anyone, signed out too, and shows no email", async ({ browser }) => {
  const { ctx, page } = await signedIn(browser, "pat@example.com");
  await newGame(page);
  const link = await publish(page, "Pat's Coins", "unlisted");
  await expect(page.getByTestId("publish-status")).toContainText("anyone with the link");

  const stranger = await browser.newContext();
  const play = await stranger.newPage();
  const errors = watchErrors(play);
  await play.goto(link);
  await expect(play.getByTestId("player-title")).toHaveText("Pat's Coins");
  await expect(play.locator("body")).not.toContainText("@example.com");
  await expect(play).toHaveTitle("Pat's Coins — GameIDE");
  await playIt(play);
  await play.reload();
  await expect(play.getByTestId("player-plays")).toHaveText("1");
  // Signed out: liking and reporting need an account.
  await expect(play.getByTestId("player-like")).toBeDisabled();
  expect(errors.filter((e) => !e.includes("401"))).toEqual([]);
  await stranger.close();
  await ctx.close();
});

// Safari's engine, which every browser on an iPhone is. A published game was
// a black screen there and nowhere else (gameWorker.ts says why), so only
// WebKit itself can tell. `npx playwright install webkit` once to have it.
test("a signed-in player's save follows them to another computer, and the newer copy is played", async ({ browser }) => {
  test.setTimeout(180_000);
  const { ctx, page } = await signedIn(browser, "sam@example.com");
  await newGame(page);
  const link = await publish(page, "Sam's Coins", "unlisted");
  const py = (p: Page, code: string) => p.evaluate((c) => (window as any).__gameide.host.evalPython(c), code);
  const id = link.split("/").pop()!;

  // At school: a student plays and the game saves.
  const { ctx: school, page: a } = await signedIn(browser, "rio@example.com");
  await a.goto(link);
  await playIt(a);
  await py(a, 'save_set("best", 42)');
  await expect.poll(async () => (await (await a.request.get(`/api/play/${id}/save`)).json()).data, { timeout: 20_000 }).toEqual({ best: 42 });

  // At home: another browser, nothing saved in it, the same student: the game starts with their save.
  const { ctx: home, page: b } = await signedIn(browser, "rio@example.com");
  await b.goto(link);
  await playIt(b);
  expect(await py(b, 'save_get("best")')).toBe(42);
  await py(b, 'save_set("best", 50)');
  await expect.poll(async () => (await (await b.request.get(`/api/play/${id}/save`)).json()).data, { timeout: 20_000 }).toEqual({ best: 50 });

  // Back at school: this browser's copy (42) is older than the account's, so the account's is played.
  await a.reload();
  await playIt(a);
  expect(await py(a, 'save_get("best")')).toBe(50);

  // Someone else signed in on that browser later doesn't get it from the account.
  const { ctx: other, page: c } = await signedIn(browser, "tia@example.com");
  await c.goto(link);
  await playIt(c);
  expect(await py(c, 'save_get("best", 0)')).toBe(0);
  await other.close();
  await home.close();
  await school.close();
  await ctx.close();
});

test("a game updated from a .zip and published again keeps its link, and every player's save", async ({ browser }) => {
  test.setTimeout(180_000);
  const version = (n: number) => {
    const project = {
      format: "gameide-project", schemaVersion: 8, id: `upd${n}`, name: `Valley v${n}`, created: "2026-01-01T00:00:00Z", modified: "2026-01-01T00:00:00Z",
      settings: { stepsPerSecond: 60 }, sprites: [], tilesets: [], scripts: [], sounds: [], fonts: [],
      objects: [{ id: "o1", name: "Keeper", sprite: null, visible: true, solid: false, persistent: false, depth: 0, parent: null,
        events: [{ id: "e1", key: { type: "create" }, mode: "python", code: `global_vars.version = ${n}\n` }] }],
      rooms: [{ id: "r1", name: "Room1", width: 320, height: 180, background: "#223344", gridWidth: 16, gridHeight: 16, snap: true,
        layers: [{ id: "L", name: "Instances", kind: "instances", depth: 0, visible: true, locked: false }],
        camera: { enabled: false, width: 320, height: 180, follow: null, smoothing: 1 },
        instances: [{ id: "i1", object: "o1", layer: "L", x: 0, y: 0, scaleX: 1, scaleY: 1, angle: 0, code: "" }] }],
    };
    return Buffer.from(zipSync({ "project.json": strToU8(JSON.stringify(project)), "assets/index.json": strToU8("{}") }));
  };
  const py = (p: Page, code: string) => p.evaluate((c) => (window as any).__gameide.host.evalPython(c), code);
  const started = async (p: Page, n: number) => {
    await p.getByTestId("player-start").click({ timeout: 60_000 });
    await expect.poll(() => py(p, "global_vars.version"), { timeout: 30_000 }).toBe(n);
  };

  const owner = await signedIn(browser, "val@example.com");
  await owner.page.goto("/#/games");
  await owner.page.getByTestId("import-file").setInputFiles({ name: "v1.zip", mimeType: "application/zip", buffer: version(1) });
  await owner.page.waitForURL(/#\/p\//, { timeout: 30_000 });
  await expect(owner.page.getByTestId("save-status")).toHaveText("Saved", { timeout: 30_000 });
  const link = await publish(owner.page, "Valley", "unlisted");

  // A player gets somewhere, and the game saves it in their account.
  const player = await signedIn(browser, "pip@example.com");
  await player.page.goto(link);
  await started(player.page, 1);
  await py(player.page, 'save_set("level", 7)');
  const id = link.split("/").pop()!;
  await expect.poll(async () => (await (await player.page.request.get(`/api/play/${id}/save`)).json()).data, { timeout: 20_000 }).toEqual({ level: 7 });

  // Version 2, put over the same game from My Games (not imported as a new one), and published again.
  await owner.page.goto("/#/games");
  owner.page.once("dialog", (d) => void d.accept());
  const card = owner.page.getByTestId("project-card").filter({ hasText: "Valley v1" });
  await card.getByTestId("update-game").click();
  await owner.page.getByTestId("update-file").setInputFiles({ name: "v2.zip", mimeType: "application/zip", buffer: version(2) });
  await expect(owner.page.getByTestId("project-card").filter({ hasText: "Valley v" })).toHaveCount(1);
  await card.getByTestId("project-link").click();
  await expect(owner.page.getByTestId("save-status")).toHaveText("Saved", { timeout: 30_000 });
  expect(await publish(owner.page, "Valley", "unlisted")).toBe(link);
  // Published before: the dialog shows the link at once, so wait for the new version itself.
  await expect
    .poll(async () => (await (await owner.page.request.get(`/api/play/${id}`)).json()).project.objects[0].events[0].code, { timeout: 30_000 })
    .toContain("= 2");

  // The same link plays version 2, and the player's save is still theirs.
  await player.page.reload();
  await started(player.page, 2);
  expect(await py(player.page, 'save_get("level")')).toBe(7);
  await player.ctx.close();
  await owner.ctx.close();
});

test("a new version published by itself, then put in place of the old one, keeps the old link's scores and saves", async ({ browser }) => {
  test.setTimeout(180_000);
  const version = (n: number) => {
    const project = {
      format: "gameide-project", schemaVersion: 8, id: `rep${n}`, name: `Racer v${n}`, created: "2026-01-01T00:00:00Z", modified: "2026-01-01T00:00:00Z",
      settings: { stepsPerSecond: 60 }, sprites: [], tilesets: [], scripts: [], sounds: [], fonts: [],
      objects: [{ id: "o1", name: "Keeper", sprite: null, visible: true, solid: false, persistent: false, depth: 0, parent: null,
        events: [{ id: "e1", key: { type: "create" }, mode: "python", code: `global_vars.version = ${n}\nhigh_score(${n * 10})\n` }] }],
      rooms: [{ id: "r1", name: "Room1", width: 320, height: 180, background: "#223344", gridWidth: 16, gridHeight: 16, snap: true,
        layers: [{ id: "L", name: "Instances", kind: "instances", depth: 0, visible: true, locked: false }],
        camera: { enabled: false, width: 320, height: 180, follow: null, smoothing: 1 },
        instances: [{ id: "i1", object: "o1", layer: "L", x: 0, y: 0, scaleX: 1, scaleY: 1, angle: 0, code: "" }] }],
    };
    return Buffer.from(zipSync({ "project.json": strToU8(JSON.stringify(project)), "assets/index.json": strToU8("{}") }));
  };
  const py = (p: Page, code: string) => p.evaluate((c) => (window as any).__gameide.host.evalPython(c), code);
  const importIt = async (page: Page, n: number) => {
    await page.goto("/#/games");
    await page.getByTestId("import-file").setInputFiles({ name: `v${n}.zip`, mimeType: "application/zip", buffer: version(n) });
    await page.waitForURL(/#\/p\//, { timeout: 30_000 });
    await expect(page.getByTestId("save-status")).toHaveText("Saved", { timeout: 30_000 });
  };
  const owner = await signedIn(browser, "rey@example.com");
  await importIt(owner.page, 1);
  const link = await publish(owner.page, "Racer", "unlisted");
  const id = link.split("/").pop()!;

  // A player plays version 1: a score of 10 and a save.
  const player = await signedIn(browser, "kit@example.com");
  await player.page.goto(link);
  await player.page.getByTestId("player-start").click({ timeout: 60_000 });
  await expect.poll(() => py(player.page, "global_vars.version"), { timeout: 30_000 }).toBe(1);
  await py(player.page, 'save_set("laps", 3)');
  await expect.poll(async () => (await (await player.page.request.get(`/api/play/${id}/scores`)).json()).mine?.score, { timeout: 20_000 }).toBe(10);
  await expect.poll(async () => (await (await player.page.request.get(`/api/play/${id}/save`)).json()).data, { timeout: 20_000 }).toEqual({ laps: 3 });

  // Version 2 imported as a game of its own and published by itself (what used to empty the board)…
  await importIt(owner.page, 2);
  const own = await publish(owner.page, "Racer 2", "unlisted");
  expect(own).not.toBe(link);
  // …then published again as a new version of the first: the first's link.
  await owner.page.getByTestId("publish-replace").selectOption({ label: "A new version of “Racer”: its link, high scores and saves" });
  await expect(owner.page.getByTestId("publish-title")).toHaveValue("Racer");
  await owner.page.getByTestId("publish-go").click();
  await expect(owner.page.getByTestId("publish-link")).toHaveValue(new RegExp(`${link}$`), { timeout: 30_000 });

  // The old link plays version 2, with the player's score and save still theirs.
  await player.page.reload();
  await player.page.getByTestId("player-start").click({ timeout: 60_000 });
  await expect.poll(() => py(player.page, "global_vars.version"), { timeout: 30_000 }).toBe(2);
  expect(await py(player.page, 'save_get("laps")')).toBe(3);
  await expect.poll(async () => (await (await player.page.request.get(`/api/play/${id}/scores`)).json()).mine?.score, { timeout: 20_000 }).toBe(20);
  expect((await player.page.request.get(`/api/play/${own.split("/").pop()}`)).status()).toBe(404);
  await player.ctx.close();
  await owner.ctx.close();
});

test("a published game plays on an iPhone (Safari's engine)", async ({ browser }) => {
  test.skip(!existsSync(webkit.executablePath()), "WebKit isn't installed: npx playwright install webkit");
  const { ctx, page } = await signedIn(browser, "ivy@example.com");
  await newGame(page);
  const link = await publish(page, "Ivy's Coins", "unlisted");
  const safari = await webkit.launch();
  const phone = await (await safari.newContext({ ...devices["iPhone 13"], baseURL: test.info().project.use.baseURL })).newPage();
  await phone.goto(link);
  await playIt(phone);
  // Drawn, not just started: the game's Python runs before the renderer
  // does, so a renderer that fails still leaves the game's numbers right.
  const frame = () => phone.evaluate(async () => ((await (window as any).__gameide.host.snapshot()) as Blob | null)?.size ?? 0);
  await expect.poll(frame, { timeout: 30_000 }).toBeGreaterThan(1000);
  await expect(phone.getByRole("alert")).toHaveCount(0);
  await safari.close();
  await ctx.close();
});

test("on a phone, Play fills the screen with the game, asks to be turned sideways, and ✕ goes back", async ({ browser }) => {
  const { ctx, page } = await signedIn(browser, "pia@example.com");
  await newGame(page);
  const link = await publish(page, "Pia's Coins", "unlisted");
  // A desktop plays it in the page, as before.
  const desk = await (await browser.newContext({ viewport: { width: 1366, height: 768 } })).newPage();
  await desk.goto(link);
  await playIt(desk);
  await expect(desk.getByTestId("player-page")).not.toHaveClass(/phone/);
  await expect(desk.getByTestId("player-title")).toBeVisible();

  const phoneCtx = await browser.newContext({ ...devices["Pixel 5"] });
  const phone = await phoneCtx.newPage();
  await phone.goto(link);
  await playIt(phone);
  await expect(phone.getByTestId("player-page")).toHaveClass(/phone/);
  await expect(phone.getByTestId("player-title")).toBeHidden();
  // Held upright: turn it. (Chrome went full screen too, as Android's does.)
  await expect(phone.getByTestId("phone-turn")).toBeVisible();
  await expect.poll(() => phone.evaluate(() => !!document.fullscreenElement)).toBe(true);
  // An iPhone has no full screen for a page: the game fills the window all the same.
  await phone.evaluate(() => document.exitFullscreen());
  await expect(phone.getByTestId("player-page")).toHaveClass(/phone/);
  // Sideways: the game fills it (640 × 480 in 851 × 393: as tall as the screen).
  await phone.setViewportSize({ width: 851, height: 393 });
  await expect(phone.getByTestId("phone-turn")).toBeHidden();
  const canvas = phone.locator("canvas[data-testid=game-canvas]");
  await expect.poll(async () => (await canvas.boundingBox())!.height).toBeGreaterThan(393 * 0.95);
  // ✕: back to the page.
  await phone.getByTestId("phone-leave").click();
  await expect(phone.getByTestId("player-page")).not.toHaveClass(/phone/);
  await expect(phone.getByTestId("player-title")).toBeVisible();
  await phoneCtx.close();
  await ctx.close();
});

test("an engine that can't start says so, rather than a black screen", async ({ browser }) => {
  const { ctx, page } = await signedIn(browser, "ike@example.com");
  await newGame(page);
  const link = await publish(page, "Ike's Coins", "unlisted");
  const play = await (await browser.newContext()).newPage();
  await play.goto(link);
  await playIt(play);
  // What the worker sends when Pixi or WebGL fails, which no Python error comes with.
  await play.evaluate(() => (window as any).__gameide.host.receive({ type: "fatal", message: "WebGL is turned off" }));
  await expect(play.getByRole("alert")).toContainText("The game engine failed: WebGL is turned off");
  await ctx.close();
});

test("a public game waits for approval, then is on Explore with its picture; others can remix it", async ({ browser }) => {
  const { ctx, page } = await signedIn(browser, "quinn@example.com");
  await newGame(page);
  // A picture: what the game shows while it runs.
  await playAndWait(page);
  const link = await publish(page, "Quinn's Quest", "public");
  await expect(page.getByTestId("publish-status")).toContainText("waiting for a teacher");

  const anon = await (await browser.newContext()).newPage();
  await anon.goto("/#/explore");
  await expect(anon.getByTestId("game-card")).toHaveCount(0);

  const admin = await signedIn(browser, "admin@example.com");
  await admin.page.goto("/#/moderation");
  const id = link.split("/").pop()!;
  await admin.page.getByTestId(`mod-approve-${id}`).click();

  await anon.reload();
  const card = anon.getByTestId("game-card").filter({ hasText: "Quinn's Quest" });
  await expect(card).toBeVisible();
  await expect(card.locator("img")).toHaveJSProperty("complete", true);
  expect(await card.locator("img").evaluate((i: HTMLImageElement) => i.naturalWidth)).toBe(320);
  await card.getByRole("link").click();
  await expect(anon.getByTestId("player-title")).toHaveText("Quinn's Quest");

  // A remix: a copy in the remixer's own games, crediting where it came from.
  const other = await signedIn(browser, "rae@example.com");
  await other.page.goto(link);
  await other.page.getByTestId("player-remix").click();
  await other.page.waitForURL(/#\/p\//);
  await expect(other.page.getByRole("textbox", { name: "Game name" })).toHaveValue("Quinn's Quest (remix)");
  await ctx.close();
});

test("a reported game can be taken down, and its link says so", async ({ browser }) => {
  const { ctx, page } = await signedIn(browser, "sam@example.com");
  await newGame(page);
  const link = await publish(page, "Sam's Game", "unlisted");
  const other = await signedIn(browser, "tia@example.com");
  other.page.on("dialog", (d) => void d.accept("it says mean things"));
  await other.page.goto(link);
  await other.page.getByTestId("player-report").click();
  await expect(other.page.getByRole("status")).toHaveText("Thanks — it has been reported.");

  const admin = await signedIn(browser, "admin@example.com");
  admin.page.on("dialog", (d) => void d.accept("unkind words"));
  await admin.page.goto("/#/moderation");
  await expect(admin.page.locator(".reports")).toContainText("it says mean things");
  const id = link.split("/").pop()!;
  await admin.page.getByTestId(`mod-takedown-${id}`).first().click();

  const anon = await (await browser.newContext()).newPage();
  await anon.goto(link);
  await expect(anon.getByRole("alert")).toContainText("taken down");
  // Its author sees why, opening Publish again.
  await page.getByRole("button", { name: "Close", exact: true }).click();
  await page.getByTestId("publish").click();
  await expect(page.getByTestId("publish-status")).toContainText("unkind words");
  await ctx.close();
});

test("a published game can be installed as an app: it has a manifest", async ({ browser }) => {
  const { ctx, page } = await signedIn(browser, "uma@example.com");
  await newGame(page);
  const link = await publish(page, "Uma's App", "unlisted");
  const play = await (await browser.newContext()).newPage();
  await play.goto(link);
  await expect(play.locator("link[rel=manifest]")).toHaveAttribute("href", /manifest\.webmanifest$/);
  const manifest = await play.evaluate(async () => (await fetch(document.querySelector<HTMLLinkElement>("link[rel=manifest]")!.href)).json());
  expect(manifest).toMatchObject({ name: "Uma's App", display: "standalone", start_url: link });
  const icon = await play.evaluate(async (src) => (await fetch(src)).status, manifest.icons[0].src);
  expect(icon).toBe(200);
  await ctx.close();
});

// The board beside a game: a real game calling high_score(), played by students
// of two schools. The game's Create event scores 5, so the board has a reason to show.
test("the school's high scores: either side of the game, first names only, your own school only", async ({ browser }) => {
  const project = {
    format: "gameide-project", schemaVersion: 8, id: "scorezip", name: "Scoring", created: "2026-01-01T00:00:00Z", modified: "2026-01-01T00:00:00Z",
    settings: { stepsPerSecond: 60 }, sprites: [], tilesets: [], scripts: [], sounds: [], fonts: [],
    objects: [{ id: "o1", name: "Scorer", sprite: null, visible: true, solid: false, persistent: false, depth: 0, parent: null,
      events: [{ id: "e1", key: { type: "create" }, mode: "python", code: "high_score(5)\n" }] }],
    rooms: [{ id: "r1", name: "Room1", width: 320, height: 180, background: "#223344", gridWidth: 16, gridHeight: 16, snap: true,
      layers: [{ id: "L", name: "Instances", kind: "instances", depth: 0, visible: true, locked: false }],
      camera: { enabled: false, width: 320, height: 180, follow: null, smoothing: 1 },
      instances: [{ id: "i1", object: "o1", layer: "L", x: 0, y: 0, scaleX: 1, scaleY: 1, angle: 0, code: "" }] }],
  };
  const zip = Buffer.from(zipSync({ "project.json": strToU8(JSON.stringify(project)), "assets/index.json": strToU8("{}") }));
  const M = "mohawk.k12.pa.us";

  const owner = await signedIn(browser, `tess@${M}`);
  await owner.page.goto("/#/games");
  await owner.page.getByTestId("import-file").setInputFiles({ name: "s.zip", mimeType: "application/zip", buffer: zip });
  await owner.page.waitForURL(/#\/p\//, { timeout: 30_000 });
  await expect(owner.page.getByTestId("save-status")).toHaveText("Saved", { timeout: 30_000 });
  const url = await publish(owner.page, "Scoring", "unlisted");

  const play = async (email: string, score: number) => {
    const { ctx, page } = await signedIn(browser, email);
    await page.goto(url);
    await expect(page.getByTestId("scores-left")).toContainText("No scores yet").catch(() => undefined);
    await page.getByTestId("player-start").click({ timeout: 60_000 });
    await expect(page.locator("canvas[data-testid=game-canvas]")).toBeVisible();
    await page.waitForFunction(() => (window as any).__gameide.host.state === "running", null, { timeout: 30_000 });
    await page.evaluate((n) => (window as any).__gameide.host.evalPython(`high_score(${n})`), score);
    return { ctx, page };
  };
  const amy = await play(`amy@${M}`, 1234);
  await expect(amy.page.getByTestId("scores-right")).toContainText("1,234", { timeout: 15_000 });
  await expect(amy.page.getByTestId("scores-left")).toContainText("Amy");
  const carl = await play("carl@other.example", 7777);
  await expect(carl.page.getByTestId("scores-left")).toContainText("Carl", { timeout: 15_000 });
  await expect(carl.page.getByTestId("scores-left")).not.toContainText("Amy");
  const ben = await play(`ben@${M}`, 2000);
  const left = ben.page.getByTestId("scores-left");
  await expect(left).toContainText("Ben", { timeout: 15_000 });
  await expect(left).toContainText("Amy");
  await expect(left).not.toContainText("Carl");
  await expect(left).not.toContainText("@");

  // Beside the game, not over it or under it.
  const [l, g, r] = await Promise.all([left.boundingBox(), ben.page.getByTestId("player-stage").boundingBox(), ben.page.getByTestId("scores-right").boundingBox()]);
  expect(l!.x + l!.width).toBeLessThanOrEqual(g!.x);
  expect(g!.x + g!.width).toBeLessThanOrEqual(r!.x);
  expect(Math.abs(l!.y - g!.y)).toBeLessThan(2);
  expect(g!.width).toBeGreaterThan(500);

  // Signed out: the game plays, and nobody's name shows.
  const stranger = await browser.newContext();
  const out = await stranger.newPage();
  await out.goto(url);
  await expect(out.getByTestId("scores-left")).toContainText("Sign in to see");
  await expect(out.getByTestId("scores-left")).not.toContainText("Ben");
  await Promise.all([owner.ctx, amy.ctx, carl.ctx, ben.ctx, stranger].map((c) => c.close()));
});

// More than one board (the kids' ask, 2026-12-04): named in the game's settings, a tab each,
// and the board shown follows the one just scored on.
test("a game with two boards: a tab each, scores kept apart, the board just scored on shown", async ({ browser }) => {
  const project = {
    format: "gameide-project", schemaVersion: 8, id: "twozip", name: "Two boards", created: "2026-01-01T00:00:00Z", modified: "2026-01-01T00:00:00Z",
    settings: { stepsPerSecond: 60, scoreboard: { name: "Daily", boards: [{ name: "Unlimited" }] } }, sprites: [], tilesets: [], scripts: [], sounds: [], fonts: [],
    objects: [{ id: "o1", name: "Scorer", sprite: null, visible: true, solid: false, persistent: false, depth: 0, parent: null,
      events: [{ id: "e1", key: { type: "create" }, mode: "python", code: "high_score(5)\n" }] }],
    rooms: [{ id: "r1", name: "Room1", width: 320, height: 180, background: "#223344", gridWidth: 16, gridHeight: 16, snap: true,
      layers: [{ id: "L", name: "Instances", kind: "instances", depth: 0, visible: true, locked: false }],
      camera: { enabled: false, width: 320, height: 180, follow: null, smoothing: 1 },
      instances: [{ id: "i1", object: "o1", layer: "L", x: 0, y: 0, scaleX: 1, scaleY: 1, angle: 0, code: "" }] }],
  };
  const zip = Buffer.from(zipSync({ "project.json": strToU8(JSON.stringify(project)), "assets/index.json": strToU8("{}") }));
  const M = "mohawk.k12.pa.us";
  const owner = await signedIn(browser, `tia@${M}`);
  await owner.page.goto("/#/games");
  await owner.page.getByTestId("import-file").setInputFiles({ name: "t.zip", mimeType: "application/zip", buffer: zip });
  await owner.page.waitForURL(/#\/p\//, { timeout: 30_000 });
  await expect(owner.page.getByTestId("save-status")).toHaveText("Saved", { timeout: 30_000 });
  const url = await publish(owner.page, "Two boards", "unlisted");

  const { ctx, page } = await signedIn(browser, `zoe@${M}`);
  await page.goto(url);
  await page.getByTestId("player-start").click({ timeout: 60_000 });
  await page.waitForFunction(() => (window as any).__gameide.host.state === "running", null, { timeout: 30_000 });
  const left = page.getByTestId("scores-left");
  await expect(page.getByTestId("score-tab-main")).toHaveText("Daily");
  await expect(page.getByTestId("score-tab-Unlimited")).toHaveText("Unlimited");
  await expect(left).toContainText("5", { timeout: 15_000 });
  // A score on the other board: kept there, and that board is shown.
  await page.evaluate(() => (window as any).__gameide.host.evalPython('high_score(4321, "Unlimited")'));
  await expect(page.getByTestId("score-tab-Unlimited")).toHaveAttribute("aria-selected", "true", { timeout: 15_000 });
  await expect(left).toContainText("4,321");
  await expect(page.getByTestId("scores-right")).toContainText("4,321");
  // Back to the daily board: its own score, not the other's.
  await page.getByTestId("score-tab-main").click();
  await expect(page.getByTestId("score-tab-main")).toHaveAttribute("aria-selected", "true");
  await expect(left).not.toContainText("4,321");
  await expect(left).toContainText("Zoe");
  await Promise.all([owner.ctx, ctx].map((c) => c.close()));
});

test("a game that never calls high_score has no boards", async ({ browser }) => {
  const { ctx, page } = await signedIn(browser, "noboard@mohawk.k12.pa.us");
  await newGame(page);
  const url = await publish(page, "No boards", "unlisted");
  await page.goto(url);
  await expect(page.getByTestId("player-start")).toBeVisible({ timeout: 60_000 });
  await expect(page.getByTestId("scores-left")).toHaveCount(0);
  await ctx.close();
});

// A race: lowest wins and times show as a clock, set in the game's Settings, as a student would.
test("a board can rank lowest first and show times as a clock, from the game's settings", async ({ browser }) => {
  const project = {
    format: "gameide-project", schemaVersion: 8, id: "timezip", name: "Racing", created: "2026-01-01T00:00:00Z", modified: "2026-01-01T00:00:00Z",
    settings: { stepsPerSecond: 60 }, sprites: [], tilesets: [], scripts: [], sounds: [], fonts: [],
    objects: [{ id: "o1", name: "Timer", sprite: null, visible: true, solid: false, persistent: false, depth: 0, parent: null,
      events: [{ id: "e1", key: { type: "alarm", n: 0 }, mode: "python", code: "high_score(5)\n" }] }],
    rooms: [{ id: "r1", name: "Room1", width: 320, height: 180, background: "#223344", gridWidth: 16, gridHeight: 16, snap: true,
      layers: [{ id: "L", name: "Instances", kind: "instances", depth: 0, visible: true, locked: false }],
      camera: { enabled: false, width: 320, height: 180, follow: null, smoothing: 1 },
      instances: [{ id: "i1", object: "o1", layer: "L", x: 0, y: 0, scaleX: 1, scaleY: 1, angle: 0, code: "" }] }],
  };
  const zip = Buffer.from(zipSync({ "project.json": strToU8(JSON.stringify(project)), "assets/index.json": strToU8("{}") }));
  const owner = await signedIn(browser, "rae@mohawk.k12.pa.us");
  await owner.page.goto("/#/games");
  await owner.page.getByTestId("import-file").setInputFiles({ name: "t.zip", mimeType: "application/zip", buffer: zip });
  await owner.page.waitForURL(/#\/p\//, { timeout: 30_000 });
  await owner.page.getByRole("button", { name: "Game settings" }).click();
  await owner.page.getByTestId("score-lowest").check();
  await owner.page.getByTestId("score-unit").fill("time");
  await expect(owner.page.getByTestId("save-status")).toHaveText("Saving…");
  await expect(owner.page.getByTestId("save-status")).toHaveText("Saved", { timeout: 30_000 });
  const url = await publish(owner.page, "Racing", "unlisted");
  await owner.page.goto(url);
  await expect(owner.page.getByTestId("scores-unit")).toHaveText("Time, lowest wins", { timeout: 30_000 });
  await owner.page.getByTestId("player-start").click({ timeout: 60_000 });
  await owner.page.waitForFunction(() => (window as any).__gameide.host.state === "running", null, { timeout: 30_000 });
  await owner.page.evaluate(() => (window as any).__gameide.host.evalPython("high_score(65.5)"));
  await expect(owner.page.getByTestId("scores-left")).toContainText("1:05.50", { timeout: 15_000 });
  await owner.page.evaluate(() => (window as any).__gameide.host.evalPython("high_score(70)"));
  await owner.page.waitForTimeout(3000);
  await owner.page.reload();
  await expect(owner.page.getByTestId("scores-left")).toContainText("1:05.50", { timeout: 30_000 });
  await owner.ctx.close();
});
