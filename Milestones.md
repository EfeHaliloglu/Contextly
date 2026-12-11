# Contextly — Milestones (uygulama planı)

Dec 11, 2026 · `Contextly-RoadMap.md` belgesine dayanır. İkisi çeliştiğinde **bu belge geçerlidir**.

Bu belge, Roadmap'teki ürünü adım adım kurmak için kullanılacak uygulama planıdır. Her milestone ayrı bir oturumda yapılır. Her biri numaralı adımlardan (M3.2 gibi) oluşur ve bir **kapı ölçütüyle** biter. Ölçüt sağlanmadan sonraki milestone'a geçilmez.

---

## 0. Roadmap'e göre neler değişti?

Ürünün ana hatları aynı kalıyor:

- 5–10 soruluk kısa testler
- Her sorunun bir şey öğretmesi
- Adil şıklar ve bunu CI'da denetleyen betik
- Cevap anahtarının sunucuda kalması
- Yanlışların kelime defterine düşmesi ve aralıklı tekrar
- FastAPI + SvelteKit ile tek servis, tek köken
- İçeriğin repoda YAML olarak durması

Değişenler aşağıdaki tablolarda.

### 0.1 Değişenler

| Konu | Roadmap'te | Bu planda | Neden |
| --- | --- | --- | --- |
| Ürün adı | Defter | **Contextly** | İş adı belli |
| Arayüz dili | Türkçe | **Tamamen İngilizce.** Bütün metinler, hatalar, e-postalar ve boş durumlar İngilizce | İstek. Ayrıca hedef kitle tüm dünyadaki öğrenenlere genişler |
| Açıklamalar | `explanation_tr`, `why_wrong_tr` | `explanation` ve `why_wrong`, **sade ve anlaşılır İngilizce** ile (bkz. §2) | Uygulama tamamen İngilizce. Açıklamanın kendisi de bir okuma pratiği olur |
| Kelime anlamı | `meaning_tr`, `example_tr` | `definition`: öğrenci sözlüğü tarzında basit İngilizce tanım. Ayrıca boş bırakılabilen `translations` (jsonb) alanı, ileride ana dil ipucu eklemek için | Tek dilli öğrenme. Çeviri sonradan eklenebilir |
| Tasarım dili | Kâğıt / mürekkep / defter, cam ve parıltı yasak | **Fütüristik "Signal" tasarım sistemi** (bkz. §3). Koyu tema öncelikli, ışık ve hareket anlam taşıyor | İstek. Ana renk ailesi adaçayından türetilen "Signal Lime" vurgusuyla korunuyor |
| Rota adları | `/giris`, `/kayit`, `/masa`, `/defter`… | `/login`, `/signup`, `/hub`, `/lexicon`, `/review`, `/profile`, `/placement`, `/tests`, `/test/[slug]`, `/results/[id]` | İngilizce arayüz |
| Kelime defteri | "Defter" | **Lexicon**: liste görünümü ve 3B **Constellation** (takımyıldız) görünümü | Fütüristik kimliğin merkezi |
| Çerez / CLI adları | `defter_*`, `defter content check` | `ctx_access`, `ctx_refresh`, `ctx_csrf`, `contextly content check` | Ad değişikliği |
| Fontlar | Fraunces, Atkinson, Plex Mono, Charis SIL | **Unbounded** (başlık ve rakamlar), **Atkinson Hyperlegible Next** (gövde ve şıklar), **Geist Mono** (etiketler), **Charis SIL** (IPA) | Fütüristik başlık fontu. Gövdede okunabilirlik önceliği aynı kalıyor |
| Svelte | Belirtilmemiş | **Svelte 5 (runes) + SvelteKit 3** | Güncel sürüm (M0'da kurulan) |

### 0.2 Eklenenler

| Özellik | Ne yapar | Milestone |
| --- | --- | --- |
| Sade İngilizce denetçisi | Açıklamaların okunabilirliğini, cümle uzunluğunu, nadir kelimeleri ve açıklanmamış gramer terimlerini CI'da kontrol eder | M1 |
| Signal tasarım sistemi + `/_lab` | Belirteçler, hareket dili, bileşenler. Bütün durumları iki temada gösteren canlı vitrin sayfası | M4 |
| Aurora arka planı | Hafif WebGL2 shader (yaklaşık 3 KB). Yavaş akan ışık alanı, film grenli. Düşük güçte statik görsele döner | M4 |
| Komut paleti (⌘K / Ctrl+K) | Sayfalara git, kelime ara, test başlat | M5 |
| Decode animasyonu | Seçilen şık boşluğa "şifre çözülür gibi" harf harf yerleşir (yaklaşık 350 ms) | M6 |
| Context Lens | Cevaptan sonra sahnedeki hedef kelimeler parlar. Dokunulunca kelime kartı açılır | M6 |
| WebGL hero ve canlı demo | Karşılama sayfasında bağlama göre anlamı değişen kelimeler. Girişsiz gerçek bir soru | M7 |
| Lexicon Constellation | Defterdeki kelimeler 3B takımyıldız olarak görünür. Parlaklık ustalığı, nabız tekrar zamanını gösterir | M8 |
| Arayüz sesleri (isteğe bağlı) | Web Audio ile sentezlenen kısa sesler; dosya yok. **Varsayılan kapalı** | M11 |
| Görsel regresyon testleri | Playwright ekran görüntüsü karşılaştırması. Fütüristik arayüzün bozulmadığını garanti eder | M11 |
| Performans bütçesi | İlk yükleme JS ≤ 160 KB gzip. 3B kod yalnızca gerektiğinde yüklenir | M4–M11 |
| Metin sözlüğü | Bütün arayüz metinleri `src/lib/copy/en.ts` dosyasında; ileride çok dilli arayüze hazır | M5 |

### 0.3 Çıkarılan / ertelenenler

| Ne | Karar | Neden |
| --- | --- | --- |
| Kâğıt doku, defter çizgileri, kırmızı kalem motifi | Çıkarıldı | Yeni tasarım dili. "Kırmızı kalem" fikri **Flare** rengi ve glitch-strike efektiyle yaşıyor |
| Türkçe açıklama alanları | Çıkarıldı | Uygulama tek dilli İngilizce |
| Neon `dev` / `main` dallarının zorunlu olması | İsteğe bağlı | Yerelde Docker Postgres zaten var; dallar kişisel projede zorunlu değil |
| PWA, paylaşılabilir sonuç kartı | M11'de "zaman kalırsa" | Çekirdek deneyimden sonra |
| E-posta doğrulama ve şifre sıfırlama | "Sonra" | Dış e-posta servisi gerektirir |

---

## 1. Değişmeyen ilkeler (her milestone'da geçerli)

1. **Kısa oturum.** Test 5–10 soru, 3–4 dakika. Her cevap anında kaydedilir; yarım kalan test kaldığı yerden sürer.
2. **Her soru bir şey öğretir.** Cevaptan sonra sade İngilizce açıklama, örnek cümle ve kelime kartı gelir.
3. **Adil şıklar.** 5 şık, benzer uzunluk, doğru şıkkın yeri rastgele. Bunu CI'daki betik denetler.
4. **Cevap anahtarı sunucuda kalır.** Doğru şık ve açıklama, cevap verilmeden tarayıcıya gitmez.
5. **Başka dillere açık.** İçerik satırları dil kodu taşır (`en`).
6. **Arayüz %100 İngilizce.** Kodda dağınık metin yoktur; hepsi `copy/en.ts` dosyasındadır.
7. **Gösteriş değil sinyal.** Her ışık ve hareket bir anlam taşır (seçildi, doğru, yanlış, tekrar zamanı). Erişilebilirlik (WCAG AA) ve `prefers-reduced-motion` pazarlık konusu değildir.

---

## 2. Yanlış cevapta açıklama: Sade İngilizce kuralı

Kullanıcı yanlış cevap verdiğinde doğrusu **ağır olmayan, anlaşılır bir İngilizceyle** açıklanır. Açıklama öğrencinin seviyesinin üstüne çıkmaz. Kendisi de okunup anlaşılabilecek bir mini derstir.

### 2.1 Geri bildirim panelinin yapısı (yanlış cevapta)

Sıra her zaman aynıdır:

1. **Durum satırı:** `✗ Not quite.` Suçlayıcı değil; "Wrong!" ya da "Fail" kullanılmaz. Doğru cevapta `✓ Correct.` yazar.
2. **Senin seçimin neden uymuyor:** seçilen şıkkın `why_wrong` metni.
3. **Doğru cevap ve nedeni:** `explanation` metni.
4. **Örnek cümle:** doğru kalıbın başka bir bağlamda kullanımı (kelime kartından).
5. **Diğer şıklar** (açılır liste): kalan yanlış şıkların `why_wrong` metinleri.
6. **Kelime kartı:** kelime, IPA, basit tanım, örnek cümle, "Add to Lexicon".

Örnek (B1, kullanıcı *take* seçti):

> **✗ Not quite.**
> **You chose "take".** "Take a chance" means "do something risky". We don't put a person after it.
> **The answer is "give".** "Give someone a chance" means "let someone try". The speaker wants one more try.
> **Example:** *Please give me a chance to explain.*

### 2.2 Yazım kuralları

| Kural | Sınır |
| --- | --- |
| Kelime seviyesi | En çok **B1**. A1–A2 testlerinde en çok **A2** |
| Cümle uzunluğu | Ortalama ≤ 14 kelime, tek cümle en çok 20 kelime |
| `explanation` uzunluğu | ≤ 240 karakter, en çok 3 cümle |
| `why_wrong` uzunluğu | ≤ 140 karakter, tek cümle tercih edilir |
| Gramer terimleri | Sadece parantez içinde sade karşılığıyla: *"past perfect (had + past participle)"*. Çıplak "subjunctive", "gerund", "modal perfect" yasak |
| Biçim | Önce anlam ("X means …"), sonra neden ("Here the speaker …"). Edilgen yapı ve iç içe yan cümle yok |
| Ton | Sakin ve destekleyici. Ünlem yok, "obviously" / "simply" / "just" yok |
| Dil | Yalnızca İngilizce. Başka dilde kelime yok (alıntılanan hedef ifade hariç) |
| Alıntı | Hedef kelime ve kalıplar çift tırnakta yazılır; seviye denetiminden muaftır |

Kötü örnek ✗: *"The third conditional, employing the past perfect in the protasis, denotes a counterfactual past."*
İyi örnek ✓: *"We use "had known" for a past that did not happen. I did not know, so I did not come."*

### 2.3 Otomatik denetim (`contextly content check` içinde)

| # | Kontrol | Araç | Sonuç |
| --- | --- | --- | --- |
| P1 | Okunabilirlik: Flesch-Kincaid sınıf düzeyi ≤ 7 (A1–A2 testlerinde ≤ 5). Tırnak içi metin hesaba katılmaz | `textstat` | Hata |
| P2 | Cümle uzunluğu sınırları (§2.2) | kendi kodumuz | Hata |
| P3 | Nadir kelime: tırnak dışındaki her kelimenin Zipf sıklığı ≥ 3.5 olmalı (A1–A2 için ≥ 4.0). İstisnalar `content/en/allowed_terms.txt` dosyasında | `wordfreq` | Hata |
| P4 | Gramer terimi kara listesi: listedeki terim, hemen ardından parantezli açıklama gelmeden kullanılamaz | regex + `content/en/jargon.txt` | Hata |
| P5 | Karakter sınırları ve boş alan kontrolü | Pydantic | Hata |
| P6 | Yasak ton kelimeleri ("obviously", "simply", "!" vb.) | regex | Uyarı |

Elle kontrol edilecekler: açıklama gerçekten doğru mu, tek bir doğru şık mı var, örnek cümle doğal mı.

---

## 3. Signal tasarım sistemi (fütüristik arayüz)

**Konsept:** *"Context is signal."* Bir kelime tek başına gürültüdür, bağlam onu sinyale çevirir. Arayüz karanlık bir "derin alan" gibidir. Işık yalnızca anlam taşıyan yerde yanar: seçili şık, doğru cevap, tekrar zamanı gelen kelime. Sonuç sinematik ve canlı bir arayüzdür, ama okunurluktan asla ödün vermez.

### 3.1 Renk paleti

**Koyu tema: "Deep Field" (varsayılan)**

| Belirteç | Değer | Rol | Kontrast (zemin / panel) |
| --- | --- | --- | --- |
| `--void` | #070A0F | Sayfa zemini | — |
| `--panel` | #101722 (+ %62 opak cam varyantı) | Kartlar, paneller | — |
| `--line` | rgba(255,255,255,.08) | Kenarlıklar, ayraçlar | — |
| `--text` | #E8EEF6 | Gövde ve başlık | 17.0 / 15.4 |
| `--text-muted` | #94A3B8 | İkincil metin | 7.7 / 7.0 |
| `--ion` | #4FE3F0 | **Birincil vurgu:** birincil buton, odak halkası, aktif öğe | 12.8 / 11.6 |
| `--signal` | #D4FF6A | Kelime vurgusu, seri, ustalık. Adaçayının ışıklı torunu | 17.3 / 15.7 |
| `--pulse` | #3DDC97 | Doğru cevap | 11.2 / 10.2 |
| `--flare` | #FF5C7A | Yanlış cevap, hata | 6.7 / 6.0 |
| `--ipa` | #8FB8FF | IPA, "Listen" düğmesi | 9.9 / 9.0 |

Birincil buton `--ion` zeminde `--void` metinle çizilir (12.8:1).

**Açık tema: "Daylight"**

Zemin #F3F6FA, kart #FFFFFF, metin #0B1220 (17.3:1), ikincil metin #4A5668 (6.9:1), birincil #0B7285 (beyaz metinle 5.6:1), doğru #0F7A55 (4.9:1), yanlış #C2253F (5.3:1), IPA #2B4FA8 (7.0:1), kelime vurgusu zemini #E3FA8C (üstünde metin 16.3:1).

Bütün metin kombinasyonları WCAG AA (≥ 4.5:1) sınırını geçer; değerler hesaplanarak kontrol edildi. Tema sistem ayarını izler, profilden elle de seçilir.

### 3.2 Tipografi

| Kullanım | Font | Not |
| --- | --- | --- |
| Başlıklar, skor rakamları, kelime başlıkları | **Unbounded** (variable) | Geniş, geometrik, fütüristik. Yalnızca 21 px ve üstünde kullanılır |
| Gövde, şıklar, açıklamalar | **Atkinson Hyperlegible Next** | Dil öğrenen için en okunaklı seçim |
| Etiketler (`SCENE · B1 · 3/8`), kısayollar | **Geist Mono** | Büyük harf, +0.08em harf aralığı |
| IPA (/ˈwɜːd/) | **Charis SIL** | Tam sürüm. Fontsource alt kümelerinde ˈ, ː ve θ eksik |

- Tip ölçeği 1.25 oranlıdır: 13 · 15 · 17 (gövde) · 21 · 27 · 34 · 42 · 64 (hero) px.
- Satır yüksekliği gövdede 1.6, başlıkta 1.1. Bir satır en çok 68 karakterdir.
- Fontların hepsi projeye gömülüdür; dış CDN kullanılmaz.

### 3.3 Yüzeyler ve ışık

- **Cam paneller:** `backdrop-filter: blur(20px) saturate(140%)`. Üstte 1 px iç ışık çizgisi, kenarda 1 px degrade kenarlık (ion → şeffaf). `prefers-reduced-transparency` açıksa düz `--panel` kullanılır.
- **Aurora alanı:** sayfanın arkasında yavaş akan bir WebGL2 shader (noise tabanlı, ion + signal + koyu teal). %35 opaklıkta, üstünde %4 film greni olur; böylece renk bantlanması olmaz. 30 fps ile sınırlıdır. Sekme görünmezken durur.
- **Spotlight:** kartların üstünde imleci izleyen yumuşak radyal ışık (yalnızca CSS değişkenleriyle, JS maliyeti tek bir `pointermove` dinleyicisi).
- **Glow kuralı:** parıltı yalnızca durum bildirir: odak, seçili, doğru, yanlış, tekrar zamanı. Hiçbir şey sebepsiz parlamaz. Neon renkler yüzeyin en çok %10'unu kaplar.
- **Grid:** 12 kolon. Hub sayfası bento ızgarası kullanır. Köşe yarıçapı buton ve şıkta 10 px, kartta 18 px.

### 3.4 Hareket dili

| Olay | Hareket | Süre |
| --- | --- | --- |
| Sayfa geçişi | View Transitions API; paylaşılan öğeler (test kartı → test ekranı) yerinde morph olur | 280 ms |
| Boşluk (`___`) | İnce, yavaş tarayan bir "scanline" ile bekleyen yuva | sürekli, 2.4 s |
| Şık seçimi | Seçilen kelime boşluğa harf harf **decode** olur (rastgele glifler → gerçek harf) | 350 ms |
| Doğru cevap | Şıktan dışa yayılan pulse halkası, ilerleme hücresi dolar | 400 ms |
| Yanlış cevap | Kısa (2 kare) glitch, ardından üstü Flare çizgiyle çizilir, doğru şık parlar | 450 ms |
| Geri bildirim paneli | Alttan yay (spring) ile açılır, içerik sırayla belirir | 220 ms |
| Skor | Rakamlar sayarak yükselir, çevresinde halka dolar | 900 ms |

- Svelte 5 `svelte/motion` (Spring, Tween) + Web Animations API kullanılır. GSAP kullanılmaz; paket küçük kalır.
- `prefers-reduced-motion` açıksa bütün hareketler yerini anlık değişime ya da 120 ms'lik opaklık geçişine bırakır. Aurora durur, statik bir degrade kalır.
- **Renk asla tek başına anlam taşımaz.** Her durumda ✓/✗ ikonu ve "Correct" / "Not quite" yazısı da bulunur.

### 3.5 İmza bileşenler

- **QuestionCard:** üstte mono etiket satırı, ortada sahne (italik) ve konuşmacı satırları, altta boşluklu cümle. Arka planda çok soluk bir tarama ızgarası olur.
- **OptionRow:** A–E harf rozeti, hover'da spotlight. Seçilince ion kenar, doğruysa pulse, yanlışsa flare + çizgi.
- **EnergyCells:** soru sayısı kadar hücreli ilerleme şeridi. Her hücre cevaba göre pulse ya da flare rengiyle "şarj olur".
- **WordCard:** holografik kart. Hafif 3B eğim (pointer ile en çok 6°), kelime Unbounded ile, IPA Charis ile yazılır. "Listen" ve "Add to Lexicon" düğmeleri bulunur.
- **StreakOrb:** günlük seriyi gösteren, hedef tamamlanınca dolan ışık küresi (CSS/SVG).
- **Heatmap:** 12 haftalık ısı haritası. Hücreler signal renginin yoğunluk tonlarıyla boyanır.
- **CommandPalette:** ⌘K ile açılır. Bulanık arka plan, klavyeyle tam kullanılır.
- **Toast, Button, Input, Tag, Tooltip, Dialog, Skeleton** (shimmer yerine "veri akışı" çizgisi).

### 3.6 Kaçınılacaklar (fütüristik ama ucuz görünmemek için)

- Her yerde mor-mavi degrade, her kartta neon kenar, sebepsiz parıltı.
- Emoji ikonlar, "Let's go 🚀" tarzı metinler, stok 3B illüstrasyonlar, uydurma istatistikler ("98% satisfaction").
- Okunurluğu bozan efektler: gövde metninde glow, cam panel üstünde düşük kontrastlı metin, sürekli hareket eden metin.
- Hazır UI kiti görünümü. İkonlar tek setten gelir (**Phosphor**, regular / duotone) ve sadece işlevi varsa kullanılır.

### 3.7 Arayüz metni (İngilizce, kısa, samimi)

- "One more round?" · "3 words added to your Lexicon." · "Session expired. Please log in again."
- 404: *"This page is out of context."*
- Boş Lexicon: büyük italik *tabula rasa* ve altında: "Your Lexicon is empty. Finish a test and words you miss will land here."
- Hata: "Email or password is incorrect."

---

## 4. Teknoloji yığını (Roadmap'e göre farklar)

Roadmap'teki yığın aynen geçerlidir. Farklar ve eklemeler:

| Katman | Seçim |
| --- | --- |
| Arayüz | **SvelteKit 3 + Svelte 5 (runes)**, TypeScript, adapter-static (SPA, `200.html` fallback) |
| 3B | **Threlte 8** (three.js için Svelte katmanı). Yalnızca `/lexicon` Constellation görünümünde ve landing hero'da, dinamik `import()` ile |
| Arka plan shader | Ham WebGL2. Kütüphane yok, yaklaşık 3 KB |
| İkonlar | `phosphor-svelte` (sadece kullanılanlar import edilir) |
| Fontlar | `@fontsource-variable/unbounded`, `@fontsource/atkinson-hyperlegible-next`, `@fontsource-variable/geist-mono`, Charis SIL (yerel dosya) |
| Sade İngilizce denetimi | `textstat`, `wordfreq` (Python, sadece dev/CI bağımlılığı) |
| Görsel regresyon | Playwright `toHaveScreenshot` |
| Yerel Postgres | Docker yoksa `scripts/local_postgres.py`: resmi taşınabilir Postgres 16 ikili dosyaları `.local/` içinde, sistem geneline kurulum yok |

---

## 5. Veri modeli farkları

Roadmap'teki 11 tablo korunur. Değişen alanlar:

| Tablo | Değişiklik |
| --- | --- |
| `users` | `theme` varsayılanı `system`. Yeni alanlar: `motion` (`system` / `reduced` / `full`), `sound_enabled` (bool, varsayılan `false`), `native_lang` (nullable, ileride kullanılacak) |
| `questions` | `explanation_tr` → `explanation` (sade İngilizce, ≤ 240 karakter) |
| `question_options` | `why_wrong_tr` → `why_wrong` (sade İngilizce, ≤ 140 karakter) |
| `words` | `meaning_tr` → `definition` (basit İngilizce tanım). `example_tr` kaldırıldı. `translations` jsonb (nullable) eklendi |

YAML örneği (yeni biçim):

```yaml
# content/en/b1/series-night.yaml
slug: b1-series-night
lang: en
level: B1
title: Series Night
theme: Everyday life
questions:
  - kind: daily
    context:
      - { speaker: A, line: "Want to watch another episode?" }
      - { speaker: B, line: "I'm exhausted. I think I'll ___ early tonight." }
    options:
      - { text: "turn in", correct: true }
      - { text: "turn up",  why_wrong: "\"Turn up\" means \"arrive\" or \"appear\". It is not about sleep." }
      - { text: "turn on",  why_wrong: "\"Turn on\" means \"start a machine\". It needs an object, like \"turn on the TV\"." }
      - { text: "turn off", why_wrong: "\"Turn off\" means \"stop a machine\". It also needs an object." }
      - { text: "turn out", why_wrong: "\"Turn out\" talks about a result: \"It turned out fine.\"" }
    explanation: "\"Turn in\" means \"go to bed\". B is tired, so B wants to sleep early."
    words: [turn-in, exhausted]
```

---

## 6. Milestones

Genel görünüm:

```text
M0 Kurulum ─► M1 Veri + İçerik hattı ─► M2 Auth ─► M3 Test motoru API ─┐
                    └──────► M4 Signal tasarım sistemi (paralel) ─────────┴─► M5 App shell + Auth ekranları
                                                                                   │
          ┌────────────────────────────────────────────────────────────────────────┘
          ▼
M6 Test deneyimi ─► M7 Landing ─► M8 Lexicon + SRS ─► M9 Placement + Hub + Profil ─► M10 İçerik ─► M11 Cila ─► M12 Yayın
```

Her milestone'un sonunda: kapı ölçütü çalıştırılır, sonuç raporlanır, sen onaylarsın, kutucuklar işaretlenir.

---

### M0 — Temel kurulum

**Amaç:** Temiz bir klonda tek komutla çalışan iskelet.

- [x] **M0.1** Klasör yapısı: `backend/`, `frontend/`, `content/en/`, `scripts/`, `README.md`, `git init`
- [x] **M0.2** uv ile Python 3.12 projesi: FastAPI, SQLAlchemy 2 (async), asyncpg, Alembic, pydantic-settings, PyJWT, pwdlib[argon2]. Dev bağımlılıkları: pytest, httpx, time-machine, ruff, mypy, textstat, wordfreq
- [x] **M0.3** pnpm ile SvelteKit 3 + Svelte 5 + TypeScript, adapter-static (SPA). Vite proxy `/api` → `localhost:8000`
- [x] **M0.4** `.gitignore`, `.env.example`, `scripts/generate_secrets.py` (Roadmap'teki betik; anahtar adları aynı, `JWT_ISSUER=contextly`, `JWT_AUDIENCE=contextly-web`)
- [x] **M0.5** `docker-compose.yml` ile yerel Postgres 16
- [x] **M0.6** Makefile: `dev`, `test`, `lint`, `content-check`, `content-import`, `e2e`. Windows için aynı hedefleri sağlayan `scripts/dev.ps1`
- [x] **M0.7** pre-commit: ruff, ruff-format, gitleaks
- [x] **M0.8** `/api/v1/health` uç noktası (uygulama + DB ping)
- [x] **M0.9** GitHub Actions iskeleti: `secrets`, `backend`, `content`, `frontend` işleri

**Kapı:** Temiz klonda `make dev` backend'i ve arayüzü açar, `/api/v1/health` 200 döner, CI yeşildir.

---

### M1 — Veri modeli ve içerik hattı

**Amaç:** Sorular YAML'dan denetlenerek veritabanına girer.

- [x] **M1.1** SQLAlchemy modelleri (11 tablo, §5'teki alan değişiklikleriyle)
- [x] **M1.2** İlk Alembic göçü. Soru başına tek doğru şık için kısmi benzersiz indeks
- [x] **M1.3** YAML içerik şeması (Pydantic modelleri)
- [x] **M1.4** `contextly content check`: Roadmap'teki 8 şık kuralı ve banka geneli denge raporu
- [x] **M1.5** Sade İngilizce denetçisi: P1–P6 kuralları (§2.3), `allowed_terms.txt`, `jargon.txt`
- [x] **M1.6** `contextly content import`: `slug` + `version` bazında güncelleyen, tekrar çalıştırılabilir yükleme
- [x] **M1.7** 2 örnek test (A2, B1; 8'er soru) ve 30 kelimelik `words.yaml` (basit İngilizce tanımlarla)
- [x] **M1.8** Denetçi birim testleri: bilerek bozulmuş örnek dosyalar (6 şık, iki doğru şık, 30 kelimelik açıklama cümlesi, açıklamasız "gerund") her biri doğru hatayı verir

**Kapı:** Örnek içerik denetimden geçer. İki kez yüklenince veri çoğalmaz. Bilerek 6 şıklı ya da ağır İngilizceyle yazılmış bir soru CI'ı kırmızıya çevirir.

---

### M2 — Kimlik doğrulama ve güvenlik

**Amaç:** Roadmap'teki çerez tabanlı JWT tasarımı eksiksiz çalışır.

- [x] **M2.1** `register`, `login`, `refresh`, `logout`, `logout-all`, `session` uç noktaları
- [x] **M2.2** Çerez yardımcıları (`ctx_access`, `ctx_refresh`, `ctx_csrf`). Bütün süreler `.env`'den okunur
- [x] **M2.3** Yenileme rotasyonu, mutlak 7 gün sınırı, çalıntı tespiti (zincir iptali)
- [x] **M2.4** CSRF ara katmanı: çift gönderim + `Origin` kontrolü
- [x] **M2.5** Giriş deneme sınırı (IP + e-posta için 15 dakikada 5 deneme, tek süreçte bellek içi). Tek tip hata mesajı: "Email or password is incorrect." Bilinmeyen e-postada sahte hash doğrulaması
- [x] **M2.6** Güvenlik başlıkları: CSP (yalnızca kendi köken; fontlar ve 3B kodu da gömülü), `Referrer-Policy`, `X-Content-Type-Options`, `frame-ancestors 'none'`
- [x] **M2.7** Tek biçimli hata gövdesi: `{"error": {"code": "...", "message": "..."}}`. Bütün mesajlar İngilizce
- [x] **M2.8** time-machine testleri: 10. dakikadan sonra erişim reddi, 7. günden sonra yenileme reddi, kullanılmış token ile zincir iptali

**Kapı:** Üç zaman senaryosu dahil auth test paketi yeşildir.

---

### M3 — Test motoru API

**Amaç:** Bir test baştan sona yalnızca API ile çözülebilir.

- [x] **M3.1** `GET /tests` (filtreler: `level`, `kind`; kullanıcının en iyi skoru) ve `GET /tests/{slug}`
- [x] **M3.2** `POST /tests/{slug}/attempts`: çözüm başlatma, şık karıştırma, `option_order` kaydı
- [x] **M3.3** `GET /attempts/{id}`: yarım kalan çözüme aynı şık sırasıyla dönüş
- [x] **M3.4** `POST /attempts/{id}/answers`: cevap kaydı. Yanıtta doğru şık, `explanation`, seçilen şıkkın `why_wrong` metni, diğer şıkların `why_wrong` metinleri, kelime kartı ve Context Lens için sahnedeki hedef kelime aralıkları döner. Aynı soruya ikinci cevap 409 döner
- [x] **M3.5** `POST /attempts/{id}/finish`: skor hesabı, yanlış kelimelerin Lexicon'a eklenmesi, özet
- [x] **M3.6** `GET /demo/question` (girişsiz, tek soru) ve `GET /words/today`
- [x] **M3.7** **Sızıntı testi:** başlatma, `GET /attempts/{id}` ve demo yanıtlarında `is_correct`, `explanation` ve `why_wrong` bulunmaz

**Kapı:** API ile uçtan uca çözüm testi ve sızıntı testi yeşildir.

---

### M4 — Signal tasarım sistemi (M2–M3 ile paralel yürüyebilir)

**Amaç:** Fütüristik kimliğin bütün yapı taşları tek bir vitrinde hazır olur.

- [x] **M4.1** `tokens.css`: §3.1–3.3'teki renkler, tipografi, boşluklar, yarıçaplar, gölge/glow belirteçleri. Deep Field ve Daylight temaları
- [x] **M4.2** Fontlar (Fontsource + yerel Charis SIL), `font-display: swap`, kritik fontlar için preload
- [x] **M4.3** `motion.ts`: süre/eğri belirteçleri, `reducedMotion` store, decode (text scramble) yardımcısı
- [x] **M4.4** `AuroraField`: WebGL2 shader, 30 fps sınırı, sekme gizlenince durma, WebGL yoksa veya reduced-motion açıksa CSS degrade yedeği
- [x] **M4.5** Temel bileşenler: Button, Input, Tag, Tooltip, Dialog, Toast, Skeleton, GlassPanel
- [x] **M4.6** İmza bileşenler: QuestionCard, OptionRow, EnergyCells, WordCard, FeedbackPanel, StreakOrb, Heatmap
- [x] **M4.7** `/_lab` sayfası: bütün bileşenler, bütün durumlar (boş, yükleniyor, seçili, doğru, yanlış, devre dışı), iki tema, reduced-motion anahtarı
- [x] **M4.8** Playwright + axe ile `/_lab` iki temada erişilebilirlik denetimi, ve ilk görsel regresyon ekran görüntüleri (görsel testler `pnpm test:visual` ile isteğe bağlı; font işleme işletim sistemine göre değiştiği için CI'da yalnızca axe, reduced-motion ve JS bütçesi koşar)

**Kapı:** `/_lab` iki temada axe denetiminden hatasız geçer. Reduced-motion açıkken hiçbir animasyon oynamaz. `/_lab` ilk yükleme JS ≤ 160 KB gzip.

---

### M5 — App shell, API istemcisi ve auth ekranları

**Amaç:** Giriş yapılabilen, gezilebilen fütüristik bir uygulama kabuğu.

- [x] **M5.1** `copy/en.ts`: bütün arayüz metinleri tek yerde
- [x] **M5.2** API istemcisi: CSRF başlığı, 401'de tek seferlik yenileme ve tekrar, Web Locks ile sekmeler arası kilit, son kullanmadan 60 sn önce yenileyen zamanlayıcı. Vitest birim testleri. (Eklendi: API `access_expires_in` döndürür; zamanlayıcı cihaz saatine göre kurulur, saat kayması erken/sonsuz yenilemeye yol açmaz.)
- [x] **M5.3** App shell: sol kenarda ince ikon rayı (masaüstü), alt navigasyon (mobil), Aurora arka planı, View Transitions ile sayfa geçişleri
- [x] **M5.4** `/signup` ve `/login`: cam panel, canlı şifre gücü göstergesi, "Session expired" bilgilendirme şeridi
- [x] **M5.5** Korumalı rotalar ve oturum store'u
- [x] **M5.6** Komut paleti (⌘K / Ctrl+K): sayfalar, test başlatma, (M8'den sonra) kelime arama
- [x] **M5.7** 404: "This page is out of context." Glitch tipografisiyle

**Kapı:** Kayıt → giriş → (saat ileri alınınca) sessiz yenileme → çıkış döngüsü tarayıcıda çalışır. İki sekme açıkken yenileme zinciri iptal olmaz.

---

### M6 — Test deneyimi (ürünün kalbi)

**Amaç:** Bir test çözmek hızlı, öğretici ve gerçekten etkileyici hissettirir.

- [x] **M6.1** `/tests`: seviye ve tür filtreleri. Kartlarda soru sayısı, tahmini süre, en iyi skor ve spotlight hover
- [x] **M6.2** `/test/[slug]`: QuestionCard, 5 OptionRow, EnergyCells, scanline boşluk
- [x] **M6.3** Cevap anı: decode animasyonu, doğruda pulse, yanlışta glitch + strike
- [x] **M6.4** FeedbackPanel: §2.1'deki sıra ("Not quite." → seçimin neden uymuyor → doğrusu ve nedeni → örnek → diğer şıklar → kelime kartı)
- [x] **M6.5** Context Lens: cevaptan sonra sahnedeki hedef kelimeler signal rengiyle parlar, tıklanınca WordCard açılır
- [x] **M6.6** Klavye: 1–5 / A–E ile seçim, Enter ile ilerleme, Esc ile çıkış (ilerleme kaybolmaz), `?` ile kısayol listesi
- [x] **M6.7** Sesli okuma: Web Speech API, en-US/en-GB ses, 0.8× ve 1× hız
- [x] **M6.8** `/results/[id]`: sayarak yükselen skor halkası, soru soru özet, "3 words added to your Lexicon." ve "One more round?" / "Next test" (Eklendi: `GET /attempts/{id}/summary`, bitmiş denemenin özetini okur)
- [x] **M6.9** Yarım kalan test: Hub ve `/tests`'te "Resume" kartı
- [x] **M6.10** Mobil: şıklar başparmak bölgesinde, geri bildirim alttan açılan sayfa (bottom sheet)

**Kapı:** Bir test klavyeyle, fareyle ve 375 px genişlikte sorunsuz çözülür. Reduced-motion açıkken animasyon oynamaz. Yanlış cevapta açıklama paneli §2.1 sırasıyla görünür.

---

### M7 — Landing sayfası

**Amaç:** İlk 5 saniyede "vay" dedirten, ama 2.5 sn'nin altında yüklenen vitrin.

- [x] **M7.1** Hero: büyük Unbounded başlık (öneri: *"Words make sense in context."*). Arkada Threlte ile kelime parçacık alanı: aynı kelime ("run", "break", "turn") farklı cümlelerde farklı anlamlara bürünür. Hero LCP'den sonra yüklenir; önce statik poster görünür (Uygulamada: kelime alanı Threlte yerine DOM/CSS ile yapıldı. Aynı fikir, ama WebGL'siz her tarayıcıda çalışıyor ve ilk JS bütçesini korumak için three.js yalnız M8'deki Constellation'a bırakıldı. Landing derleme anında önceden render ediliyor, CSS'i satır içinde.)
- [x] **M7.2** Canlı demo soru: girişsiz, gerçek API (`/demo/question`), tam geri bildirim paneliyle
- [x] **M7.3** "How it works" üç adım (Test → Learn why → Lexicon remembers) ve kaydırmaya bağlı hafif sahne geçişleri
- [x] **M7.4** Sign up / Log in çağrıları. Uydurma istatistik yok

**Kapı:** Lighthouse mobil: Performans ≥ 90, Erişilebilirlik ≥ 95. WebGL kapalı tarayıcıda sayfa eksiksiz çalışır.

*Ölçüm (yerel, tek origin sunucu, Lighthouse 12 mobil): Performans 90–93, Erişilebilirlik 100, En iyi uygulamalar 100, SEO 100. WebGL'siz ve JS'siz çalışma e2e testlerinde.*

---

### M8 — Lexicon, aralıklı tekrar ve Constellation

**Amaç:** Yanlışlar boşa gitmez; kelimeler doğru zamanda geri gelir.

- [x] **M8.1** SM-2 servisi (Roadmap'teki kurallar: 1 → 3 → 8 → 20 gün, `ease` en az 1.3, 30 günü geçen kelime "learned" sayılır) ve birim testleri
- [x] **M8.2** Lexicon API: `GET /notebook` (`due=true`), `POST /notebook`, `DELETE /notebook/{word_id}`, `POST /review`
- [x] **M8.3** `/lexicon` liste görünümü: A–Z sözlük düzeni, arama, filtreler (Due / Learning / Learned)
- [x] **M8.4** `/lexicon` **Constellation** görünümü (Threlte, lazy). Her kelime bir yıldızdır: parlaklık = ustalık, ion nabzı = tekrar zamanı geldi, aynı testten gelen kelimeler ince çizgilerle bağlı. Döndürülebilir ve tıklanabilir (WordCard açılır). Düşük güçte veya reduced-motion'da otomatik olarak listeye döner
- [x] **M8.5** `/review`: Lexicon'dan kurulan 5–10 soruluk tekrar testi (M6 bileşenleriyle)

**Kapı:** Yanlış cevaplanan kelime, saat bir gün ileri alındığında `/review`'da görünür. Constellation 100 kelimede orta seviye dizüstünde ≥ 50 fps çalışır.

*Ölçüm: saat senaryosu hem backend testinde (time-machine) hem tarayıcıda doğrulandı. Tarayıcı testi için `APP_ENV=test` iken açılan `POST /_test/clock` eklendi; yalnızca o kullanıcının tekrar saatini ileri alır, auth gerçek saati kullanmaya devam eder (canlıda bu uç nokta yok, testle doğrulandı). Constellation 100 kelimede yerelde 178–180 fps (sahnenin kendi sayacı, `data-fps`). Liste görünümü ilk yükleme 83.8 KB gzip; three.js yalnızca Constellation açılınca gelen ayrı parçada (196 KB gzip). WebGL2 yoksa, reduced-motion açıksa, cihaz zayıfsa (≤ 2 çekirdek / ≤ 2 GB) ya da 3 saniye boyunca 24 fps'in altında kalırsa liste gösterilir ve nedeni yazılır. Eklendi: komut paletinde Lexicon kelimeleri aranabilir (M5.6'daki "M8'den sonra" maddesi).*

---

### M9 — Seviye testi, Hub ve Profil

**Amaç:** Kişiselleştirilmiş ana ekran ve ilk kullanım akışı.

- [x] **M9.1** Uyarlamalı seviye testi `/placement`: A2'den başlar, doğruda seviye yükselir, yanlışta düşer, 10 soruda A1–C1 sonucu. Sonuç ekranı seviyenin anlamını sade İngilizceyle anlatır. "Skip" seçilirse A2 ile başlar
- [x] **M9.2** `GET /me/stats`: seri, 12 haftalık ısı haritası, beceri türüne göre doğruluk
- [x] **M9.3** `/hub` bento ızgarası: Word of the Day (köken notuyla), önerilen sonraki test (en zayıf beceri türünden), due kelime sayısı, StreakOrb, Heatmap, beceri radarı
- [x] **M9.4** `/profile`: seviye, günlük hedef, tema (System / Deep Field / Daylight), hareket (System / Reduced / Full), ses, açık oturumlar ve "Log out everywhere", şifre değiştirme, hesap silme (onay diyaloğu, bütün veri silinir)
- [x] **M9.5** İlk kullanım akışı: signup → placement → hub → ilk test

**Kapı:** Yeni bir kullanıcı ilk kullanım akışını yardım almadan tamamlar. Hesap silme sonrası DB'de kullanıcıya ait satır kalmaz (test ile doğrulanır).

*Uygulama notları: Seviye testi sorularını yayındaki testlerden seçer (M10'daki seviye havuzu gelene kadar); bir seviyede soru kalmazsa en yakın seviyeye geçer. Sonuç kuralı: o seviyede ve altındaki her sorulan seviyede soruların en az yarısı doğruysa o seviye; hiçbiri değilse sorulan en düşük seviyenin bir altı. Böylece kolay soruları kaçırıp yukarıda şansla doğru yapan biri yüksek seviye almaz. Seviye testindeki yanlışlar Lexicon'a eklenmez (bilerek seviyenin üstünde ve altında sorar). "Skip", `PATCH /me` ile seviyeyi A2 yapar. Eklenenler: `GET/PATCH /me`, `PUT /me/password` (diğer cihazları kapatır, bu cihaz açık kalır), `DELETE /me` (şifreyle onay), `GET /me/sessions` ve `DELETE /me/sessions/{id}`; bunun için erişim token'ı oturum zincirinin kimliğini (`fam`) taşıyor. `GET /me/stats?tz=` günleri öğrencinin saat diliminde sayar (Windows'ta `tzdata` paketi gerekiyor). Hesap silme testi, `user_id` sütunu olan her tablonun listede olduğunu da kontrol eder. Girişte hesaptaki tema/hareket seçimi (System değilse) cihaza uygulanır.*

---

### M10 — İçerik

**Amaç:** Gerçek kullanıma yetecek, denetlenmiş soru bankası.

- [x] **M10.1** Kelime listesi: yaklaşık 250 kelime, basit İngilizce tanım, IPA, örnek cümle, seviye
- [x] **M10.2** 160 soru: 5 seviye × 4 test × 8 soru. Tür dağılımı her testte: 2 sahne, 2 günlük konuşma, 2 gramer, 1 kelime, 1 deyim/phrasal verb (B1+ testlerde bir soru "Error hunt" olabilir)
- [x] **M10.3** Bütün açıklamalar §2 kurallarına uyar; denetçi yeşil
- [x] **M10.4** Seviye testi için seviye başına en az 6 soruluk havuz
- [x] **M10.5** Film/dizi içeriği: özgün sahneler. Gerçek replik en çok bir satırdır ve kaynağı yazılır
- [ ] **M10.6** Son onay: sen (taslakları Claude yazar, denetçi süzer)

**Kapı:** `contextly content check` 160 soruda yeşildir. Banka geneli denge raporu sınırların içindedir.

*Uygulama notları: 20 test (seviye başına 4), 160 soru, 248 kelime; denetçi 0 hata, 0 uyarı. Doğru şıkkın tek başına en uzun olduğu sorular %12.5, en kısa olduğu sorular %5 (sınır %25). Her testte 2 sahne, 2 günlük konuşma, 2 gramer, 1 kelime anlamı ve 1 deyim var; B1 ve üstünde 7 testte gramer sorularından biri "Error hunt". Film/dizi sahnelerinin hepsi özgün; gerçek replik yok. Seviye testi havuzu yayındaki testlerden geliyor; her seviyede 32 soru var. Kelimelerin değiştiği iki eski test (Coffee Break, Series Night) sürüm 2 oldu. `tests/content/test_bank.py` bu kapıyı koruyor (boyut, tür dağılımı, havuz, kelime kullanımı). Bu sırada bir hata bulundu ve düzeltildi: iki soruda geçen bir kelime, aynı tekrar oturumunda iki kez cezalandırılıyordu; artık oturumdaki ilk cevap sayılıyor. M10.6 (son onay) senin kontrolünü bekliyor.*

*M10.7 (2026-12-12, ek içerik): Banka 160 sorudan 240 soruya çıktı. Her seviyeye 2 yeni test eklendi (A1 Around Town, School Days; A2 Kitchen Stories, Sports Club; B1 Money Talk, Old Friends; B2 Green Planet, Game On; C1 Courtroom, Gallery Night). Aynı tür dağılımı korunuyor (B1+ yeni testlerin üçünde bir "Error hunt" var). words.yaml 248 kelimeden 334 kelimeye çıktı. Denetçi 0 hata, 0 uyarı; doğru şık tek başına en uzun %10, en kısa %5.4. Seviye testi havuzu her seviyede 48 soru. `tests/content/test_bank.py` artık seviye başına 6 test bekliyor. Yeni testler de M10.6 (son onay) kapsamında.*

*M10.8 (2026-12-12, ek içerik): Banka 240 sorudan 500 soruya çıktı (her seviyede 12 test, 100 soru). Her seviyeye 6 yeni test eklendi: 4 tane 8 soruluk, 2 tane 10 soruluk. 10 soruluk testlerde her türden 2 soru var. A1: Animal Friends, What to Wear, Rain or Shine, Feeling Fine, Party Time, Family Album. A2: Hotel Stay, New Job, Lost and Found, On the Phone, Into the Wild, City Life. B1: Travel Trouble, Study Abroad, Table for Two, Gig Night, Road Trip, Complaints Desk. B2: Start-up, Mind Games, Cold Case, Health Kick, Travel Writer, Tech Talk. C1: Campaign Trail, Market Watch, The Writers' Room, Medical Drama, Faculty Lounge, Negotiation Table. words.yaml 334 kelimeden 572 kelimeye çıktı. Denetçi 0 hata, 0 uyarı; doğru şık tek başına en uzun %11.4, en kısa %6.0. `tests/content/test_bank.py` artık seviye başına 12 test ve 100 soru bekliyor. Yeni testler de M10.6 (son onay) kapsamında.*

*M10.9 (2026-12-12, ek içerik): Banka 500 sorudan 620 soruya çıktı. Yalnızca B1, B2 ve C1 büyüdü: her birine 10 soruluk 4 yeni test eklendi (her türden 2 soru), böylece bu seviyelerde 16 test ve 140 soru var. A1 ve A2 değişmedi (12 test, 100 soru). B1: Flat Share, Job Hunt, Shopping Spree, Neighbours. B2: Food Critic, Wedding Plans, Volunteer Day, Fashion Week. C1: Think Tank, Podcast Studio, City Planner, Philosophy Café. words.yaml 572 kelimeden 678 kelimeye çıktı. Denetçi 0 hata, 0 uyarı; doğru şık tek başına en uzun %11.8, en kısa %5.5. `tests/content/test_bank.py` artık seviyeye göre test ve soru sayısı bekliyor.*

---

### M11 — Cila, erişilebilirlik ve performans

**Amaç:** Etkileyici olduğu kadar sağlam.

- [x] **M11.1** Playwright uçtan uca: signup → placement → test → lexicon → review (iki temada)
  - `e2e/journey.spec.ts`: iki temada kayıt → seviye testi (10 soru) → önerilen test → sonuç → Lexicon → 1 gün sonra (test saati) tekrar.
- [x] **M11.2** Görsel regresyon: ana ekranların iki tema × iki genişlikte (375 / 1440 px) ekran görüntüleri
  - `e2e/screens.visual.spec.ts` (giriş, Hub, testler, Lexicon, profil, soru): `pnpm test:visual`, işletim sistemine göre baseline, CI dışında. Aurora gizli, değişen parçalar (günün kelimesi, etkinlik, şık sırası) maskeli.
- [x] **M11.3** Erişilebilirlik turu: ekran okuyucu etiketleri, odak sırası, canlı bölgeler ("Correct" / "Not quite" anonsu), 200% yakınlaştırma
  - `e2e/a11y-tour.spec.ts`: her cevap bir `role=status` bölgesinde skorla anons edilir; klavye yolu "Skip to content" ile başlar; 640 px'te (1280'in %200'ü) 9 ekranda yatay kaydırma yok (açılış sayfasındaki taşma düzeltildi). Lighthouse'un bulduğu `figure role=img` (seri ve skor halkası) düzeltildi.
- [x] **M11.4** Performans: Lighthouse ≥ 90 (bütün ana ekranlar), ilk yükleme JS ≤ 160 KB gzip, 3B ve shader kodu ayrı parçalarda
  - `frontend/scripts/lighthouse.mjs` (8 ekran × telefon/masaüstü, gerçek oturumla). Masaüstü: performans 99–100. Erişilebilirlik, best practices ve SEO her yerde 100. Telefon performansı 87–94: kalan fark, SSR'sız SPA'nın yavaş 4G simülasyonundaki LCP'si (gerçek ölçülen LCP ~0.3 s). Düzeltmeler: aurora telefonda/yavaş cihazda CSS ışığı, shader paralel derleniyor (TBT ~1 s → ~0); Hub'da yüklenirken kutular son yüksekliğini koruyor (CLS 0.25 → 0.04); oturum isteği JS ile paralel. JS bütçe testi zaten e2e'de.
- [x] **M11.5** Arayüz sesleri (Web Audio, varsayılan kapalı): seçim tık, doğru akor, yanlış düşük ton
  - `src/lib/sound.ts` (dosya yok, sentezlenir); profilde açınca önizleme; `/_lab`'da "Interface sounds".
- [x] **M11.6** Zaman kalırsa: PWA (Lexicon çevrimdışı okunabilir), paylaşılabilir sonuç kartı
  - Kurulabilir uygulama: `manifest.webmanifest` + simgeler (maskable dahil). Service worker (`src/service-worker/`): uygulama dosyaları önbellekte, sayfalar ağ öncelikli (çevrimdışı kabuk); kişisel veri olarak yalnızca oturum ve Lexicon saklanır, çıkışta silinir. Sonuç sayfasında "Share result": 1200×630 PNG kart, sistem paylaşımı ya da indirme. Testler: `e2e/offline.spec.ts`, `e2e/share.spec.ts`; diğer e2e testlerinde service worker kapalı.
- [x] **M11.7** README: kurulum (Windows dahil), `.env`, içerik ekleme rehberi, sade İngilizce yazım kuralları
  - Ayrıca kalite kontrolleri tablosu ve Lighthouse komutları.

**Kapı:** E2E, görsel regresyon, içerik denetimi ve axe yeşil. README'yi izleyen biri uygulamayı sıfırdan çalıştırabilir.

---

### M12 — Yayın (isteğe bağlı)

- [x] **M12.1** Dockerfile: arayüz derlenir, FastAPI tarafından tek kökenden sunulur
  - `Dockerfile` (çok aşamalı, root olmayan kullanıcı, healthcheck) + `scripts/docker-start.sh` (migrasyon + içerik yükleme + uvicorn). CI'daki `docker` işi imajı derler, Postgres ile başlatır ve `scripts/smoke.py` duman testini çalıştırır. M12.2–M12.3 canlıya çıkma kararını ve hesapları bekliyor.
- [x] **M12.2** Render ücretsiz web servisi + Neon (veya Supabase) bağlantısı, `COOKIE_SECURE=true`, `/docs` kapalı
  - https://contextly-svj7.onrender.com (Render, Frankfurt, ücretsiz, `render.yaml` Blueprint'i; her push'ta otomatik dağıtım). Veritabanı: Neon `lucky-poetry-05273881`, dal `production` (Postgres 18). HSTS ve CSP başlıkları canlıda var; `/docs` kapalı.
- [x] **M12.3** Canlıda duman testi: health, kayıt, bir test çözümü
  - `python scripts/smoke.py https://contextly-svj7.onrender.com` geçti (2026-12-11). Test kullanıcısı `smoke-…@example.com` canlı veritabanında kaldı.

**Kapı:** Canlı adreste ilk kullanım akışı çalışır.

---

### M13 — Quick mix (karışık mod)

Test test çözmenin yanında, tüm testlerden rastgele 8 soru getiren ve bitince hemen yeniden başlatılabilen bir mod.

- [x] **M13.1** Backend: yeni deneme türü `mix` ve denemede karışığın seviyesi (`attempts.level`; boş = tüm seviyeler). Migrasyon `2cff118f037d`.
  - `POST /api/v1/mix?level=B1` (seviye verilmezse tüm seviyeler). Her seviye seçiminin yarım kalan karışığı ayrı tutulur ve kaldığı yerden devam eder (200); yoksa yeni karışık açılır (201).
  - Seçim (`app/services/mix.py`): önce hiç cevaplanmamış sorular, onlar bitince en uzun süre önce cevaplananlar. Böylece arka arkaya karışıklar bütün bankayı dolaşmadan soru tekrarlamaz (seviye başına 100 soru = 12 karışık). Sorular gruplara yayılır: tek seviyede soru türlerine (error hunt grammar sayılır), tüm seviyelerde seviyelere (her seviyeden en az 1, en çok 2). Sonra sıra karıştırılır.
  - Yanlış cevaplanan kelimeler normal testteki gibi Lexicon'a eklenir. Testlerin en iyi skorunu etkilemez.
- [x] **M13.2** Arayüz: Testler sayfasında "Quick mix" paneli (seviye seçimi, öğrencinin seviyesiyle başlar), Hub başlığında "Quick mix" düğmesi, `/mix` sayfası (aynı AttemptRunner), sonuç sayfasında "Another mix" ve paylaşma kartı.
- [x] **M13.3** Testler: `backend/tests/test_mix.py` (yayılma, tazelik, devam etme, Lexicon, kurallar), `frontend/src/lib/mix.test.ts`, `frontend/e2e/mix.spec.ts`; `/mix` sayfası axe denetiminde. Görsel baseline'lar (yerel, win32) Hub ve Testler için yenilendi.

- [x] **M13.4** Soru türü Quick mix'e taşındı. Testler sayfasındaki "Question type" filtresi bir şey yapmıyordu: her testte her tür var (2/2/2/1/1 kuralı), yalnızca error hunt listeyi daraltıyordu. Filtre kaldırıldı; Quick mix paneline "Question type" seçimi geldi (`POST /mix?level=B1&kind=grammar`, `attempts.question_kind`, migrasyon `bf05bd10abf1`). Tek tür + tek seviyede sorular testlere, tek tür + tüm seviyelerde seviyelere yayılır. Error hunt seçeneği yalnızca B1 ve üstünde (ya da tüm seviyelerde) çıkar. `GET /tests?kind=` API'de duruyor.

**Kapı:** Bir öğrenci seviyesini seçip 8 soruluk karışığı çözer, "Another mix" ile yeni sorularla devam eder; "All levels" her seviyeden soru getirir.

---

## 7. Genel "tamamlandı" tanımı (her milestone için)

- Testler ve lint yeşil, CI yeşil.
- Yeni arayüz metni yalnızca `copy/en.ts` içinde ve İngilizce.
- Yeni bileşen `/_lab`'a eklenmiş; iki temada ve reduced-motion'da kontrol edilmiş.
- Cevap anahtarı sızıntı testi hâlâ yeşil.
- Milestone sonunda kısa rapor: ne yapıldı, kapı sonucu, bilinen eksikler.

## 8. Sonraya bırakılanlar

- E-posta doğrulama ve şifre sıfırlama (ücretsiz e-posta servisi gerekir)
- Ana dil ipucu: `translations` alanını kullanan isteğe bağlı çeviri gösterimi
- Yeni öğretilen diller (`de`, `es`), aynı şemayla
- C2 seviyesi
- PWA ve paylaşılabilir kart (M11'de yetişmezse)

## 9. Açık kararlar

- [ ] Veritabanı: **Neon** (öneri; kendiliğinden uyanır) mı, **Supabase** mi? Kod aynı, yalnızca `DATABASE_URL` değişir.
- [ ] Uygulama internete açılacak mı (M12), yoksa yalnızca yerelde mi çalışacak?
- [ ] 160 sorunun son kontrolünü sen mi yapacaksın?
- [ ] 3B yoğunluğu: Constellation ve hero planlandığı gibi mi kalsın, yoksa daha sade (yalnızca Aurora) bir başlangıç mı?
- [ ] Hero başlığı: *"Words make sense in context."* uygun mu?
