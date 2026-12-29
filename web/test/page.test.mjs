// Checks the running page, without a browser: `npm test`, with the API and the page started.
import assert from "node:assert/strict";
import { test } from "node:test";

const SITE = process.env.NILOTHEA_SITE ?? "http://127.0.0.1:3000";
const STATUE = "objects/ent_je46341";
const get = (path, headers = {}) => fetch(`${SITE}/${path}`, { redirect: "manual", headers });
const plain = (html) => html.replace(/<script[\s\S]*?<\/script>/g, "").replace(/<!-- -->/g, "").replace(/<[^>]+>/g, " ").replace(/&#x27;/g, "'").replace(/\s+/g, " ");

/** Sends the form as a browser with scripts switched off would. */
async function askWithoutScripts(lang, fields, path = STATUE) {
  const page = await (await get([lang, path].filter(Boolean).join("/"))).text();
  const form = page.match(/<form[\s\S]*?<\/form>/)[0];
  const body = new FormData();
  for (const [input] of form.matchAll(/<input type="hidden"[^>]*>/g)) {
    const value = (name) => input.match(new RegExp(` ${name}="([^"]*)"`))?.[1].replace(/&quot;/g, '"').replace(/&amp;/g, "&") ?? "";
    body.append(value("name"), value("value"));
  }
  for (const [name, value] of Object.entries(fields)) body.append(name, value);
  const response = await fetch([SITE, lang, path].filter(Boolean).join("/"), { method: "POST", body, headers: { Origin: SITE } });
  assert.equal(response.url.includes("?"), false, "the question must not appear in an address");
  return plain((await response.text()).match(/<div class="answer"[\s\S]*?<\/form>/)[0]);
}

test("each language has its own direction and the draft warning", async () => {
  for (const [lang, dir, draft] of [["en", "ltr", "Draft."], ["ar", "rtl", "مسودة."], ["de", "ltr", "Entwurf."],
    ["fr", "ltr", "Brouillon."], ["it", "ltr", "Bozza."], ["es", "ltr", "Borrador."]]) {
    const html = await (await get(`${lang}/${STATUE}`)).text();
    assert.match(html, new RegExp(`<html lang="${lang}" dir="${dir}"`));
    assert.ok(plain(html).includes(draft));
  }
});

test("an address without a language follows the visitor's phone", async () => {
  for (const [wanted, lang] of [["ar-EG,en;q=0.5", "ar"], ["de", "de"], ["fr", "fr"], ["ja", "en"]]) {
    const response = await get(STATUE, { "Accept-Language": wanted });
    assert.equal(new URL(response.headers.get("location"), SITE).pathname, `/${lang}/${STATUE}`);
  }
});

test("missing pages say so", async () => {
  for (const path of ["en/objects/ent_nothing", "ar/nothing", "de/objects/ent_nothing/label", "en/objects/..%2F..%2Fhealth"]) {
    assert.equal((await get(path)).status, 404, path);
  }
});

test("only our own scripts may run, and nothing is loaded from elsewhere", async () => {
  const response = await get(`en/${STATUE}`);
  const policy = response.headers.get("content-security-policy");
  assert.match(policy, /script-src 'self' 'nonce-[^']+' 'strict-dynamic' 'wasm-unsafe-eval';/);
  assert.equal(/'unsafe-/.test(policy), false);
  const html = await response.text();
  for (const [, url] of html.matchAll(/<(?:script|link|img)[^>]*(?:src|href)="([^"]+)"/g)) assert.ok(url.startsWith("/"), url);
});

test("differing sources are shown together", async () => {
  const html = await (await get(`en/${STATUE}`)).text();
  const box = html.match(/<h3>The material<\/h3>[\s\S]*?<\/section>/)[0];
  for (const stone of ["black granite", "granodiorite", "black basalt"]) assert.ok(box.includes(stone), stone);
  assert.ok(box.includes('class="differ"'));
});

test("the cast is never presented as the original", async () => {
  const html = await (await get("en/objects/ent_cast_1933")).text();
  assert.ok(plain(html).includes("Modern plaster cast"));
  assert.equal(html.includes("nature original\">The original</p></div>"), false);
});

test("a question works without scripts, in three languages", async () => {
  assert.match(await askWithoutScripts("en", { question: "What is it made of?" }), /sources differ.*granite.*granodiorite.*basalt/is);
  assert.match(await askWithoutScripts("ar", { question: "من عثر على التمثال؟" }), /غير ثابت/);
  assert.match(await askWithoutScripts("de", { suggested: "Wer war Djedhor?" }), /Djedhor/);
});

test("an empty or foreign question gets a clear reply", async () => {
  assert.match(await askWithoutScripts("en", { question: "  " }), /Write a question first/);
  assert.match(await askWithoutScripts("en", { question: "<b>What is the price of gold?</b>" }), /do not|outside/i);
});

test("the label carries a code and speaks one language", async () => {
  const html = await (await get(`ar/${STATUE}/label`)).text();
  assert.match(html, /aria-label="QR: http:\/\/[^"/]+\/"/);
  assert.match(await (await get("ar/objects/ent_cast_1933/label")).text(), /aria-label="QR: http[^"]*\/objects\/ent_cast_1933"/);
  assert.ok(html.includes("امسح الرمز"));
  for (const words of ["Scan to read and ask", "Scannen, lesen und fragen"]) assert.equal(html.includes(words), false);
});

test("the first page is the journey, with every stop and its sources", async () => {
  const start = await get("", { "Accept-Language": "it" });
  assert.equal(new URL(start.headers.get("location"), SITE).pathname, "/it");
  for (const lang of ["ar", "en", "fr", "de", "it", "es"]) {
    const html = await (await get(lang)).text();
    for (const stop of ["pour", "man", "words", "child", "basin", "found", "stone", "pieces"]) {
      const section = html.match(new RegExp(`<section id="${stop}"[\\s\\S]*?</section>`))?.[0];
      assert.ok(section, `${lang} ${stop}`);
      if (stop !== "pour") assert.ok(section.includes("evidence"), `${lang} ${stop} has no source`);
      const picture = section.match(/src="(\/stills\/[^"]+)"/)[1];
      assert.equal((await get(picture.slice(1))).headers.get("content-type"), "image/webp");
    }
    assert.ok(html.includes("CC BY 4.0"));
    assert.ok(plain(html).includes("1933"), "the first screen says that this is a cast");
    assert.equal((html.match(/class="differ"/g) ?? []).length >= 2, true, "sources that differ stay together");
  }
});

test("the menu offers six languages and the page itself speaks one", async () => {
  const html = await (await get("ar")).text();
  const menu = html.match(/<details class="languages"[\s\S]*?<\/details>/)[0];
  assert.deepEqual([...menu.matchAll(/<a href="\/(\w\w)"/g)].map((m) => m[1]), ["ar", "en", "fr", "de", "it", "es"]);
  assert.equal((menu.match(/aria-current="true"/g) ?? []).length, 1);
  const rest = plain(html.replace(menu, ""));
  assert.equal(/They poured|Sie gossen|On versait|Versavano|Vertían/.test(rest), false);
});

test("a question we could not read gets our own questions to choose from", async () => {
  const reply = await askWithoutScripts("fr", { question: "Combien de gosses avait Djedhor ?" }, "");
  assert.match(reply, /Vouliez-vous dire/);
  assert.match(await askWithoutScripts("it", { question: "Quanto costa parcheggiare?" }), /./);
});

const BROUGHT_IN = { ent_met_546037: "50.85", ent_cleveland_106337: "1924.421" };

test("an object brought in from a museum has the same page as any other, in every language", async () => {
  for (const [id, number] of Object.entries(BROUGHT_IN)) {
    for (const lang of ["ar", "en", "de", "fr", "it", "es"]) {
      const response = await get(`${lang}/objects/${id}`);
      assert.equal(response.status, 200);
      const text = plain(await response.text());
      assert.ok(text.includes(number));
      assert.equal(/Djedhor|Djed-Hor|جد حور/.test(text), false, `${lang} ${id} speaks of another object`);
    }
  }
});

test("a page names what the sources do not tell", async () => {
  const text = plain(await (await get("en/objects/ent_met_546037")).text());
  assert.match(text, /What we do not know yet The sources we have read do not give: where it was found/);
});

test("an object brought in answers without scripts", async () => {
  const answer = await askWithoutScripts("fr", { suggested: "En quoi est fait cet objet ?" }, "objects/ent_cleveland_106337");
  assert.ok(answer.includes("marble"), answer);
});

test("the time line shows every whole object, oldest first, each with its source", async () => {
  const text = plain(await (await get("en/objects")).text());
  const order = ["360\u2013343 BC", "323\u2013317 BC", "1475\u20131499", "1933", "No date in the sources we read"].map((s) => text.indexOf(s));
  assert.ok(order.every((at, n) => at > 0 && (n === 0 || at > order[n - 1])), String(order));
  for (const lang of ["ar", "de", "fr", "it", "es"]) assert.equal((await get(`${lang}/objects`)).status, 200);
});
