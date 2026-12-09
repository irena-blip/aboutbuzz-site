# aboutbuzz.com – navodila za delo na tej strani

## Ključno načelo (vedno upoštevaj)
**Video mnenja so ključna vrednost aboutbuzz in morajo naročnikom (znamkam) prinesti korist.**
Cilj objave video mnenja na aboutbuzz.com je, da znamko **pozicionira višje v SEO in GEO**
(Google, ChatGPT, Claude, Perplexity …). Zato:

- **Transkripti in besedilo ocen morajo biti v HTML ob nalaganju strani** (ne samo prek JavaScripta),
  da jih preberejo Googlebot in AI boti, ki JS ne izvajajo (GPTBot, ClaudeBot, PerplexityBot).
- Vsak video ima **schema.org VideoObject** (name, description, thumbnailUrl, uploadDate, contentUrl,
  transcript, inLanguage) v JSON-LD.
- Nobena sprememba ne sme odstraniti transkriptov, besedila ocen ali schema oznak. Pred objavo
  preveri, kaj vidi crawler brez JavaScripta (`curl` strani in iskanje besedila transkripta).
- AI boti morajo imeti dostop (robots.txt jih ne blokira; v Cloudflare je dostop za AI bote vklopljen).
- Javni so samo **odobreni videi z vodnim žigom**; izvirniki in neodobreni videi ne smejo biti javni.
- Znački **Verified Tester / Verified Purchase** sta EU registrirani in obvezni; prikaz mora ustrezati podatku `product_source`.

## Kako je stran zgrajena
- Statična stran (HTML/CSS/JS) na Cloudflare Pages, repozitorij `irena-blip/aboutbuzz-site`, objava ob vsakem pushu na `main`.
- Strani se generirajo s `tools/build.py` (ne urejaj `*/index.html` ročno – spremeni build in ga zaženi).
- `/video-reviews/` se ob gradnji napolni z ocenami iz WordPressa (`/wp-json/aboutbuzz-public/v1/stories`),
  vključno s transkripti in JSON-LD; GitHub Action jo osveži vsak dan.
- Na aboutbuzz.com stran streže Worker `cloudflare/worker.js` (Cloudflare račun, kjer je domena) samo za
  `/`, `/pricing*`, `/howitworks*`, `/about*`, `/video-reviews*`, `/assets/*`; vse ostalo je WordPress
  (WooCommerce, My Account, pripomoček `aboutbuzz/v1`, `wp-content`). Izklop v sili: spremenljivka `ENABLED=false`.
- WordPress odrezek (WPCode »aboutbuzz cloud«): `wordpress/abz-public-stories.php`.
- Povezave na WordPress: `assets/js/config.js`.

## Pisanje
- Besedila na strani so v angleščini; komunikacija z lastnico (Irena) v slovenščini.
- Commiti kot `aboutbuzz site <noreply@aboutbuzz.com>` (brez osebnih e-mailov).
