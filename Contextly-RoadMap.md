# Defter — İngilizce öğrenme uygulaması yol haritası

Dec 10, 2026 · @efe

## Ürün özeti

Defter, Türkçe konuşanlara İngilizceyi 5–10 soruluk kısa testlerle öğreten ve yanlış yapılan her kelimeyi kişisel bir kelime defterine işleyen bir web uygulamasıdır. Çalışma adı, okulda tutulan "kelime defteri" alışkanlığından geliyor; değiştirmek serbest.

Bir test 3–4 dakika sürer. Sorular film ve dizi sahnelerinden, günlük konuşmalardan ve gramer kalıplarından gelir. Her cevaptan sonra kısa bir açıklama ve bir kelime kartı gösterilir.

**Temel ilkeler**

1. **Kısa oturum.** Test 5–10 soru. Her cevap anında kaydedilir; yarıda bırakılan test kaldığı yerden sürer.
2. **Her soru bir şey öğretir.** Cevaptan sonra "neden" açıklaması, örnek cümle ve kelime kartı gelir. Sadece doğru/yanlış göstermek yetmez.
3. **Adil şıklar.** 5 şık, benzer uzunluk, doğru şıkkın yeri rastgele. Bu kurallar elle değil, bir denetim betiğiyle CI'da kontrol edilir.
4. **Cevap anahtarı sunucuda kalır.** Doğru şık ve açıklama, kullanıcı cevaplamadan tarayıcıya gönderilmez. Puanı sunucu hesaplar.
5. **Başka dillere açık.** Her içerik satırı bir dil kodu taşır (`en`). İkinci bir dil eklemek yeni içerik demektir, yeni kod değil.
6. **Elle yapılmış his.** Görsel dil kâğıt, mürekkep ve sözlük maddesi üzerine kurulur. Hazır şablon görünümünden kaçınılır.

Hedef kullanıcı: A1–C1 arası İngilizce öğrenen, arayüzü Türkçe kullanan yetişkinler. Seviyeler CEFR ölçeğiyle adlandırılır; C2 ileriye bırakılır.

## Teknoloji yığını ve mimari

Backend FastAPI, arayüz SvelteKit ile yazılır ve ikisi tek bir serviste, aynı alan adından sunulur. Böylece oturum çerezleri hep aynı kökende kalır; CORS ve üçüncü taraf çerez sorunları hiç oluşmaz.

| Katman | Seçim | Neden |
| --- | --- | --- |
| Backend | Python 3.12+, FastAPI | İstenen çatı; OpenAPI belgesini kendisi üretir |
| Veri erişimi | SQLAlchemy 2.0 (async) + asyncpg | Düz Postgres; veritabanı sağlayıcısı değişse kod değişmez |
| Şema göçleri | Alembic | Her şema değişikliği repoda sürümlenir |
| Ayarlar ve doğrulama | Pydantic v2 + pydantic-settings | `.env` dosyasını tip güvenli okur |
| Kimlik | PyJWT + pwdlib\[argon2\] | FastAPI belgelerinin güncel önerisi ([kaynak](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)) |
| Arayüz | SvelteKit (adapter-static, SPA modu) + TypeScript | Küçük paket, yerleşik geçiş animasyonları |
| Stil | Elle yazılmış CSS + tasarım belirteçleri (CSS değişkenleri) | Hazır UI kitlerinin şablon görüntüsünden kaçmak için |
| Fontlar | Fontsource ile projeye gömülü | Dış CDN yok; daha hızlı ve gizlilik dostu |
| Test | pytest + httpx, Vitest, Playwright | Birim, API ve uçtan uca testler |
| Paket yönetimi | uv (Python), pnpm (JS) | Hızlı ve kilit dosyalı kurulum |
| CI | GitHub Actions | Repo zaten GitHub'da |

**Mimari kararlar**

1. **Tek köken.** FastAPI `/api/v1/*` altında JSON uç noktalarını, kök yolda ise derlenmiş arayüzü sunar. Geliştirmede Vite, `/api` isteklerini 8000 portuna yönlendirir; böylece geliştirme ortamı da tek kökenli çalışır.
2. **Önce API.** Arayüz sadece JSON API ile konuşur. İleride bir mobil uygulama aynı uç noktaları kullanabilir.
3. **İçerik = kod.** Sorular repoda `content/en/` altındaki YAML dosyalarında durur. Bir komut bunları denetler ve veritabanına yükler; soru eklemek bir commit demektir.
4. **Katmanlar.** `routers` (HTTP) → `services` (iş kuralları) → `models` (veritabanı). Router'lar iş kuralı içermez; servisler HTTP'den habersizdir.

&#91;embedded content: Mimari · tek servis, tek köken, içerik hattı\]

Kullanıcı yalnızca tek bir adresle konuşur. Sorular ise kodla aynı yoldan gelir: önce denetlenir, sonra veritabanına yüklenir.

## Veritabanı önerisi ve şema

Önerim Neon'un ücretsiz Postgres planı. Supabase de aynı kodla çalışır; iki seçenek arasındaki fark yalnızca `.env` içindeki bağlantı adresidir.

Neon'u öne çıkaran şey hareketsizlik davranışı. Bu uygulama çoğu zaman sadece GitHub'da duracak ve seyrek açılacak. Supabase ücretsiz projeleri bir hafta düşük aktiviteden sonra duraklatır ve panelden elle açmak gerekir; Neon ise 5 dakika sonra uyur ve ilk istekte birkaç yüz milisaniyede kendiliğinden uyanır.

|  | Neon Free | Supabase Free |
| --- | --- | --- |
| Depolama | 1 GB / proje ([kaynak](https://neon.com/faqs/free-plan-limits-and-quotas)) | 0,5 GB / aktif proje ([kaynak](https://supabase.com/changelog/33121-relaxing-database-size-limit-on-free-plan-0-5-gb-database-size-per-project)) |
| Hareketsiz kalınca | 5 dk sonra uyur, istekle kendisi uyanır ([kaynak](https://neon.com/faqs/best-free-low-cost-managed-postgres-services)) | 1 hafta sonra duraklatılır, elle açılır ([kaynak](https://supabase.com/docs/pricing)) |
| Proje sınırı | 100 proje | 2 aktif proje |
| Hesaplama | 100 CU-saat / proje / ay | Paylaşımlı küçük sunucu |
| Artısı | Dallanma: `dev` ve `main` için ayrı veritabanı kopyası | Tanıdık panel, tablo editörü, bağlı Supabase aracı |

**Bağlantı ve ortamlar**

- Bağlantı adresi `.env` içinde: `DATABASE_URL=postgresql+asyncpg://KULLANICI:SIFRE@HOST/defter?ssl=require`.
- Yerel geliştirme ve testler için `docker-compose.yml` ile Postgres 16 çalışır. CI'da aynı imaj GitHub Actions servis konteyneri olarak kalkar.
- Neon'da `main` dalı canlı veri, `dev` dalı denemeler içindir.
- Supabase seçilirse iki ek adım var: bağlantıda IPv4 uyumlu "Session pooler" adresi kullanılır ve her tabloda RLS açılır. RLS açık ama politikasız tablolar, Supabase'in otomatik REST API'sinden okunamaz; tablo sahibi rolüyle bağlanan backend bundan etkilenmez.

**Tablolar**

| Tablo | Ne tutar | Önemli alanlar |
| --- | --- | --- |
| `users` | Hesaplar | `id` (uuid), `email` (benzersiz, küçük harfe çevrilmiş), `display_name`, `password_hash`, `level` (A1–C1, seviye testine kadar boş), `daily_goal`, `theme`, `created_at` |
| `refresh_tokens` | 7 günlük oturum zincirleri | `jti` (uuid), `user_id`, `family_id`, `token_hash` (SHA-256), `absolute_expires_at`, `used_at`, `revoked_at`, `user_agent` |
| `languages` | Öğretilen diller | `code` (`en`), `name`; yeni dil = yeni satır |
| `tests` | 5–10 soruluk testler | `slug`, `lang_code`, `level`, `title`, `theme`, `is_published`, `version` |
| `questions` | Sorular | `test_id`, `position`, `kind`, `context` (jsonb: sahne ve konuşmacı satırları), `prompt`, `explanation_tr`, `grammar_tag` |
| `question_options` | 5 şık | `question_id`, `text`, `is_correct`, `why_wrong_tr`; soru başına tek doğru şık kısmi benzersiz indeksle zorlanır |
| `words` | Sözlük maddeleri | `lang_code`, `headword`, `pos`, `ipa`, `meaning_tr`, `example_en`, `example_tr`, `level`, `origin_note` |
| `question_words` | Sorunun öğrettiği kelimeler | `question_id`, `word_id` |
| `attempts` | Bir testin bir çözümü | `user_id`, `test_id`, `kind` (normal / seviye / tekrar), `option_order` (jsonb), `status`, `score`, `started_at`, `finished_at` |
| `attempt_answers` | Verilen cevaplar | `attempt_id`, `question_id`, `option_id`, `is_correct`, `time_ms` |
| `notebook_entries` | Kelime defteri ve tekrar takvimi | `user_id`, `word_id`, `source` (yanlış cevap / elle), `ease`, `interval_days`, `due_at`, `reps`, `lapses` |

Günlük seri ve ısı haritası ayrı tabloda tutulmaz; `attempt_answers` üzerinden hesaplanır. Böylece aynı veri iki yerde tutulmaz.

## Kimlik doğrulama

Giriş yapan kullanıcıya iki JWT verilir: 10 dakikalık erişim token'ı ve 7 günlük yenileme token'ı. İkisi de JavaScript'in okuyamadığı HttpOnly çerezlerde durur. 7 gün dolunca kullanıcı yeniden giriş yapar.

| Çerez | İçerik | Ömür | Ayarlar |
| --- | --- | --- | --- |
| `defter_access` | Erişim JWT'si: `sub`, `jti`, `type=access`, `iat`, `exp`, `iss`, `aud` | 10 dk | HttpOnly, Secure, SameSite=Lax, Path=/api |
| `defter_refresh` | Yenileme JWT'si: `sub`, `jti`, `fam`, `type=refresh`, `exp` | Girişten itibaren en çok 7 gün | HttpOnly, Secure, SameSite=Strict, Path=/api/v1/auth |
| `defter_csrf` | Rastgele CSRF değeri | Yenileme token'ıyla aynı | Secure, SameSite=Strict, Path=/, JavaScript okuyabilir |

**Oturumun yaşam döngüsü**

1. **Giriş veya kayıt.** Şifre Argon2 ile doğrulanır. Sunucu yeni bir oturum zinciri (`family_id`) açar ve üç çerezi yazar.
2. **Normal istek.** Tarayıcı erişim çerezini kendisi gönderir. Backend imzayı ve `exp`, `type`, `aud` alanlarını doğrular.
3. **10 dakikada bir yenileme.** Arayüz, erişim token'ının bitmesine 60 saniye kala `POST /api/v1/auth/refresh` çağırır. 401 alan her istek de bir kez yenileme dener, sonra tekrarlanır.
4. **Rotasyon.** Her yenilemede eski token "kullanıldı" diye işaretlenir ve aynı zincirde yenisi verilir. Yeni token'ın bitişi, zincirin ilk girişteki bitişidir; 7 gün kayarak uzamaz.
5. **Çalıntı tespiti.** Kullanılmış bir yenileme token'ı yeniden gelirse bütün zincir iptal edilir ve kullanıcı çıkışa zorlanır.
6. **7 gün dolunca.** Yenileme 401 döner. Arayüz "Oturumun sona erdi, tekrar giriş yap" mesajıyla `/giris` sayfasına yönlendirir.
7. **Çıkış.** Zincir iptal edilir, çerezler silinir. "Tüm cihazlardan çık" kullanıcının bütün zincirlerini iptal eder.

**Birden fazla sekme.** İki sekme aynı anda yenileme yaparsa rotasyon bunu çalıntı sanabilir. Arayüz yenilemeyi Web Locks API (`navigator.locks`) ile tek seferde bir sekmeye indirir. Kilidi alan sekme, son 30 saniyede başka bir sekmenin yenilediğini görürse yenilemeyi atlar.

**CSRF koruması.** Durum değiştiren her istek (POST, PUT, PATCH, DELETE) `X-CSRF-Token` başlığında `defter_csrf` çerezinin değerini taşır. Ayrıca `Origin` başlığı uygulamanın kendi adresiyle eşleşmelidir. Giriş ve kayıtta henüz çerez olmadığı için yalnızca `Origin` kontrolü yapılır.

**Şifre ve giriş kuralları**

- Şifre en az 10, en çok 128 karakter. Hash: `PasswordHash.recommended()` (Argon2id).
- E-posta kayıtlı değilse bile sahte bir hash doğrulanır; yanıt süresi e-postanın varlığını ele vermez.
- Hata mesajı tektir: "E-posta veya şifre hatalı."
- Aynı IP ve e-posta için 15 dakikada 5 başarısız deneme sonrası 429 döner.

**Gizli anahtarlar ve .env**

JWT imza anahtarları elle yazılmaz; Python'un `secrets` modülüyle üretilir ve sadece `.env` dosyasında durur. Erişim ve yenileme token'ları ayrı anahtarlarla imzalanır; biri sızarsa diğeri etkilenmez. Uygulama, anahtar yoksa veya 32 bayttan kısaysa açılmayı reddeder.

```python
# scripts/generate_secrets.py
import secrets
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV, EXAMPLE = ROOT / ".env", ROOT / ".env.example"
KEYS = ("JWT_ACCESS_SECRET", "JWT_REFRESH_SECRET")

if not ENV.exists():
    shutil.copy(EXAMPLE, ENV)

lines = ENV.read_text(encoding="utf-8").splitlines()
for key in KEYS:
    current = next((l for l in lines if l.startswith(f"{key}=")), f"{key}=")
    if current.split("=", 1)[1].strip():
        continue  # var olan anahtarın üzerine asla yazma
    lines = [l for l in lines if not l.startswith(f"{key}=")]
    lines.append(f"{key}={secrets.token_urlsafe(64)}")
    print(f"{key} üretildi")

ENV.write_text("\n".join(lines) + "\n", encoding="utf-8")
```

```bash
# .env.example (commit'lenir, değerler boş)
APP_ENV=development
APP_ORIGIN=http://localhost:5173
DATABASE_URL=
JWT_ACCESS_SECRET=
JWT_REFRESH_SECRET=
JWT_ALGORITHM=HS256
JWT_ISSUER=defter
JWT_AUDIENCE=defter-web
ACCESS_TOKEN_MINUTES=10
REFRESH_TOKEN_DAYS=7
COOKIE_SECURE=false
```

```bash
# .gitignore
.env
.env.*
!.env.example
```

Canlı ortamda `COOKIE_SECURE=true` olur. Ek güvenlik olarak commit'ler `gitleaks` ile taranır; yanlışlıkla eklenen bir anahtar push edilmeden yakalanır.

## API uç noktaları

Tüm uç noktalar `/api/v1` altındadır ve JSON konuşur. "Kimlik" sütunu boş olanlar dışındakiler geçerli bir erişim çerezi ister.

| Yöntem | Yol | Kimlik | Ne yapar |
| --- | --- | --- | --- |
| POST | `/auth/register` |  | Hesap açar, oturumu başlatır (üç çerez) |
| POST | `/auth/login` |  | E-posta ve şifreyle giriş, yeni oturum zinciri |
| POST | `/auth/refresh` | Yenileme çerezi | Token'ları döndürür, yeni erişim çerezi yazar |
| POST | `/auth/logout` | ✓ | Bu oturum zincirini kapatır |
| POST | `/auth/logout-all` | ✓ | Bütün cihazlardaki oturumları kapatır |
| GET | `/auth/session` | ✓ | Kullanıcı özeti ve `access_expires_at` (arayüzün yenileme zamanlayıcısı için) |
| GET | `/me` | ✓ | Profil, seviye, günlük hedef, tema |
| PATCH | `/me` | ✓ | Ad, günlük hedef, tema günceller |
| PUT | `/me/password` | ✓ | Eski şifreyi doğrulayıp değiştirir, diğer oturumları kapatır |
| DELETE | `/me` | ✓ | Hesabı ve tüm verisini siler |
| GET | `/me/stats` | ✓ | Seri, son 12 haftanın ısı haritası, beceriye göre doğruluk |
| POST | `/placement` | ✓ | 10 soruluk uyarlamalı seviye testini başlatır |
| GET | `/tests` | ✓ | Test listesi; `level`, `kind` filtreleri ve kullanıcının en iyi skoru |
| GET | `/tests/{slug}` | ✓ | Test bilgisi: başlık, tema, soru sayısı, tahmini süre |
| POST | `/tests/{slug}/attempts` | ✓ | Çözüm başlatır; soruları cevapsız ve karıştırılmış şıklarla döner |
| GET | `/attempts/{id}` | ✓ | Yarım kalan çözüme aynı şık sırasıyla döner |
| POST | `/attempts/{id}/answers` | ✓ | Tek cevap kaydeder; doğru şık, açıklama ve kelime kartını döner |
| POST | `/attempts/{id}/finish` | ✓ | Skoru hesaplar, yanlış kelimeleri deftere ekler, özet döner |
| GET | `/notebook` | ✓ | Kelime defteri; `due=true` ile sadece tekrar zamanı gelenler |
| POST | `/notebook` | ✓ | Kelimeyi elle deftere ekler |
| DELETE | `/notebook/{word_id}` | ✓ | Kelimeyi defterden çıkarır |
| POST | `/review` | ✓ | Tekrar zamanı gelen kelimelerden 5–10 soruluk bir tekrar testi kurar |
| GET | `/words/today` |  | Günün kelimesi ve köken notu |
| GET | `/words/{id}` | ✓ | Kelime kartı |
| GET | `/demo/question` |  | Karşılama sayfasındaki girişsiz deneme sorusu |
| GET | `/health` |  | Uygulama ve veritabanı durumu |

**Kurallar**

- Cevap anahtarı yalnızca `POST /attempts/{id}/answers` yanıtında ve o soru cevaplandıktan sonra görünür. Bunun için ayrı bir test yazılır.
- Şık sırası çözüm başlarken karıştırılır ve `attempts.option_order` alanında saklanır.
- Aynı soruya ikinci cevap 409 döner; cevap değiştirmek yoktur.
- Hata gövdesi tek biçimdedir: `{"error": {"code": "invalid_credentials", "message": "E-posta veya şifre hatalı."}}`.
- `/docs` ve `/openapi.json` yalnızca `APP_ENV=development` iken açıktır.

## Soru içeriği ve kalite kuralları

Her test 5–10 sorudan oluşur ve türleri karışıktır; 8 soruluk tipik bir testte 2 sahne, 2 günlük konuşma, 2 gramer, 1 kelime ve 1 deyim sorusu bulunur. Şık kuralları bir denetim betiğiyle otomatik kontrol edilir; kurala uymayan soru CI'dan geçemez.

| Tür | Ne ölçer | Biçim |
| --- | --- | --- |
| Sahne | Film ve dizi dilindeki kalıplar | Kısa sahne tarifi + replikteki boşluk |
| Günlük konuşma | Kafe, havalimanı, iş yeri gibi durumlarda doğal cevap | İki kişilik diyalog, son satır eksik |
| Gramer | Bir yapının doğru kullanımı | Tek cümle, boşluk doldurma |
| Kelime | Bağlamdan anlam çıkarma | Altı çizili kelimenin anlamı |
| Deyim ve phrasal verb | Kalıp ifadeler | Durumu anlatan cümle + ifade seçimi |
| Hata avı | Dikkat ve gramer farkındalığı | Cümlenin hatalı parçasını seçme (B1 ve üstü) |

**Örnek sorular**

Sahne (B1). *Yağmurlu bir gece, eski bir dedektif bürosu.* — "I'm not asking you to trust me. I'm asking you to \_\_\_ me a chance." Şıklar: give · take · make · have · keep. Doğrusu *give*: "give someone a chance" kalıp bir eşdizimdir. *Take a chance* ise "risk almak" demektir ve kişi nesnesi almaz.

Gramer (B2). "If I \_\_\_ about the meeting, I would have come." Şıklar: had known · have known · would know · was knowing · did know. Doğrusu *had known*: geçmişe dönük koşul cümlesi (third conditional). Şıklar 8–11 karakter arasındadır; uzunluk ipucu vermez.

```yaml
# content/en/b1/dizi-gecesi.yaml
slug: b1-dizi-gecesi
lang: en
level: B1
title: Dizi gecesi
theme: Günlük hayat
questions:
  - kind: daily
    context:
      - { speaker: A, line: "Want to watch another episode?" }
      - { speaker: B, line: "I'm exhausted. I think I'll ___ early tonight." }
    options:
      - { text: "turn in", correct: true }
      - { text: "turn up", why_wrong: "'turn up' bir yere gelmek, ortaya çıkmak demektir." }
      - { text: "turn on", why_wrong: "'turn on' bir cihazı açmak demektir ve nesne ister." }
      - { text: "turn off", why_wrong: "'turn off' kapatmak demektir ve nesne ister." }
      - { text: "turn out", why_wrong: "'turn out' bir şeyin sonucunu anlatır: 'It turned out fine.'" }
    explanation: "'turn in' günlük dilde yatmaya gitmek demektir."
    words: [turn-in, exhausted]
```

**Otomatik denetlenen kurallar (`defter content check`)**

1. Her soruda tam 5 şık ve tam 1 doğru şık vardır.
2. Şıklar birbirinden farklıdır; boşluk ve büyük/küçük harf yok sayılır.
3. Uzunluk dengesi: en uzun şık, en kısa şıkkın 1,5 katını geçemez (karakter). Kelime sayıları arasındaki fark en çok 1'dir.
4. Banka geneli denge: doğru şık, soruların en çok %25'inde tek başına en uzun şıktır. Aynı sınır en kısa şık için de geçerlidir; rastgele beklenti %20'dir.
5. "Hepsi", "Hiçbiri", "All of the above" ve "None of the above" yasaktır.
6. Her yanlış şıkta `why_wrong` (en çok 140 karakter), her soruda `explanation` (en çok 280 karakter) zorunludur.
7. Test 5–10 sorudur; seviye ve tür etiketi zorunludur; her soru en az bir kelimeye bağlanır.
8. Doğru şıkkın dosyadaki sırası önemsizdir; sunucu her çözümde şıkları karıştırır.

**Elle kontrol edilenler**

- Bütün şıklar aynı dil bilgisi kalıbındadır: hepsi fiil, hepsi aynı zaman ya da hepsi aynı sözcük türü.
- Tek bir şık doğrudur; "ikisi de olur" durumu yoktur.
- Kelimeler seviyeye uygundur; A2 testinde C1 kelimesi çıkmaz.

**Film ve dizi içeriği.** Repo herkese açık olacağı için gerçek replikler tek satırı geçmez ve kaynağı yazılır. Ağırlık, bilinen türlerden esinlenen özgün sahnelerdedir; bu telif riskini düşük tutar.

**İlk sürüm içeriği.** 5 seviye × 4 test × 8 soru = 160 soru. Taslakları Opus yazar, denetim betiği süzer, son onay senindir.

## Tasarım sistemi

Görsel dil bir kelime defteri üzerine kurulur: kâğıt zemin, koyu yeşil mürekkep, ana renk adaçayı yeşili (#CDD9B9), düzeltmeler için öğretmen kırmızı kalemi ve kelime vurgusu için fosforlu kalem. Ana renk açık bir ton olduğu için metin rengi olarak değil, yüzey ve ikincil buton rengi olarak kullanılır; birincil butonlar aynı renk ailesinin koyu tonu olan yosun yeşilidir.

&#91;image: Defter tasarım önizlemesi: renk paleti, tipografi, cevaplanmış soru kartı ve koyu tema\]

Önizleme gerçek fontlar ve aşağıdaki belirteçlerle çizildi. Soru kartında 3. soru yanlış cevaplanmış hâliyle görünüyor.

**Renk paleti (açık tema)**

| Belirteç | Hex | Rol | Kontrast |
| --- | --- | --- | --- |
| `--sage-300` | #CDD9B9 | Ana renk: ikincil buton, seçili şık, ilerleme şeridi | Mürekkep metinle 10,8:1 |
| `--sage-100` | #E7EEDD | Hover zeminleri, etiket zeminleri |  |
| `--sage-50` | #F3F7EE | Alternatif bölüm zemini |  |
| `--moss-700` | #506237 | Birincil buton, aktif sekme, odak halkası | Kâğıt rengi metinle 6,3:1 |
| `--moss-800` | #384527 | Birincil buton üzerine gelince ve basılıyken |  |
| `--paper` | #FAF8F2 | Sayfa zemini |  |
| `--card` | #FFFDF8 | Soru kartı, paneller |  |
| `--rule` | #E4E0D3 | Defter çizgileri, ayıraçlar, kenarlıklar |  |
| `--ink` | #1E2419 | Başlıklar ve gövde metni | Kâğıt üzerinde 15:1 |
| `--ink-muted` | #5B6352 | İkincil metin, açıklamalar | 5,9:1 |
| `--ink-blue` | #2F4B7C | Bağlantılar, IPA, "dinle" düğmesi | 8,2:1 |
| `--red-pen` | #B4472C | Yanlış cevap, hata mesajları | 5,1:1 |
| `--correct` | #2E7D5B | Doğru cevap | 4,7:1 |
| `--highlight` | #F2DE8A | Kelime vurgusu (fosforlu kalem) | Zemin rengi, üstünde mürekkep metin |

Bütün metin kombinasyonları WCAG AA (4,5:1) sınırını geçer.

**Koyu tema: "Gece defteri"**

Zemin #161B13, kart #1E251A, çizgi #2F3829, metin #E8ECDF, ikincil metin #A3AC97 (7,4:1). Burada ana renk #CDD9B9 birincil buton olur ve üzerinde koyu mürekkep metin kullanılır. Kırmızı kalem #E58A6E (6,8:1), doğru #6CC49A, mürekkep mavisi #9DB4E0 olarak açılır. Tema sistem ayarını izler; profilden elle de seçilir.

**Tipografi**

| Kullanım | Font | Neden |
| --- | --- | --- |
| Başlıklar, kelime maddeleri, skor rakamları | Fraunces (değişken serif) | Sözlük maddesi hissi; optik boyut ekseni büyük yazıda inceltir |
| Gövde, arayüz, şıklar | Atkinson Hyperlegible Next | Okunabilirlik için tasarlandı; I, l ve 1 kolayca ayrılır |
| Etiketler (SAHNE · B1 · 3/8), klavye kısayolları | IBM Plex Mono | Küçük boyut, +0,04em harf aralığı |
| Okunuş (/ˈwɜːd/) | Charis SIL | IPA için tasarlandı; SIL'in sitesinden tam sürümü kullanılır, çünkü Fontsource alt kümelerinde ˈ, ː ve θ yok |

- Türkçe karakterler: Fraunces, Atkinson Hyperlegible Next ve IBM Plex Mono'nun Fontsource dosyalarında ğ, ş, ı, İ, ç, ö, ü ve â eksiksiz var (dosyalar tek tek kontrol edildi).
- Tip ölçeği 1,25 oranlıdır: 13, 15, 17 (gövde), 21, 27, 34, 42 px. Satır yüksekliği gövdede 1,55, başlıkta 1,15. Bir satır en çok 68 karakterdir.
- Boşluklar 4 px tabanlıdır: 8, 12, 16, 24, 32, 48. Köşe yarıçapı butonda ve şıkta 6 px, kartta 12 px.
- Gölge yerine 1 px `--rule` kenarlık kullanılır. Tek gölge, açılan paneller içindir.

**Defter motifleri**

- Soru kartı bir sözlük maddesi gibi dizilir: üstte mono etiket satırı, altında sahne veya diyalog, en altta boşluklu cümle.
- Kart zemininde 28 px arayla çok soluk defter çizgileri, solda kırmızı kalem renginde %12 opak bir kenar boşluğu çizgisi bulunur.
- Boşluk (`___`) altı çizili boş bir alan olarak görünür. Cevaptan sonra seçilen kelime soldan sağa "mürekkeple yazılır" (300 ms).
- Yanlış şıkın üstü kırmızı kalemle çizilir ve yanında ✗ ile "Yanlış" yazar. Doğru şık yeşil sol çizgi, ✓ ve "Doğru" alır; renk tek başına anlam taşımaz.
- İlerleme, soru sayısı kadar parçalı bir şeritir. Her parça cevaplanınca doğru ya da yanlış rengini alır.
- Hareketler 150–220 ms ve ease-out'tur. Sayfa geçişleri View Transitions API ile yapılır; `prefers-reduced-motion` açıksa animasyonlar kapanır.

**Kaçınılacaklar**

- Mor-mavi gradyanlar, cam efekti, parlayan kenarlar.
- Emoji ikonlar, "Hemen başla 🚀" tarzı metinler, stok 3D illüstrasyonlar.
- Inter ile Tailwind'in varsayılan gri tonları, her kartta büyük gölge, her şeyin ortalandığı hero alanları.
- Uydurma istatistik kartları ("%98 memnuniyet").
- İkonlar tek bir setten gelir (Phosphor, regular ağırlık) ve yalnızca bir işlevi olduğunda kullanılır.

**Arayüz dili.** Metinler Türkçe, kısa ve samimidir: "Bir sayfa daha?", "Defterine 3 kelime eklendi.", 404 sayfasında "Bu sayfa sözlükte yok." Boş durumlar tipografiktir: büyük italik bir kelime ve tek satır açıklama, örneğin *tabula rasa* — "Defterin şimdilik boş. İlk testten sonra burası dolmaya başlar."

## Ekranlar ve kullanıcı akışları

Uygulama 12 ekrandan oluşur. İlk kez gelen kullanıcı kayıttan sonra seviye testine, oradan ana sayfa olan "Masa"ya geçer.

| Ekran | Yol | İçerik |
| --- | --- | --- |
| Karşılama | `/` | Tek cümlelik tanıtım, giriş yapmadan çözülebilen canlı bir deneme sorusu, Kaydol ve Giriş |
| Kayıt | `/kayit` | Ad, e-posta, şifre (uzunluk göstergesi), gizlilik onayı |
| Giriş | `/giris` | E-posta ve şifre; oturum süresi dolduysa bilgilendirme şeridi |
| Seviye testi | `/seviye` | 10 uyarlamalı soru, sonunda A1–C1 sonucu ve anlamı; atlanırsa A2 ile başlar |
| Masa | `/masa` | Günün kelimesi, önerilen sıradaki test, tekrar zamanı gelen kelime sayısı, günlük seri, 12 haftalık ısı haritası |
| Testler | `/testler` | Seviye ve türe göre filtre; her kartta soru sayısı, tahmini süre, en iyi skor |
| Test | `/test/[slug]` | Soru kartı, 5 şık, geri bildirim paneli, parçalı ilerleme şeridi |
| Sonuç | `/test/[slug]/sonuc/[id]` | Skor, soru soru özet, deftere eklenen kelimeler, "Tekrar et" ve "Sıradaki test" |
| Kelime defteri | `/defter` | A–Z sözlük düzeni, arama, filtreler: tekrar zamanı gelen, öğreniliyor, öğrenildi |
| Tekrar | `/tekrar` | Defterden kurulan 5–10 soruluk tekrar testi |
| Profil | `/profil` | Seviye, günlük hedef, tema, açık oturumlar, şifre değiştirme, hesap silme |
| 404 | — | "Bu sayfa sözlükte yok." |

**İlk kullanım akışı**

1. Karşılama sayfasındaki deneme sorusunu çözer ve açıklamayı görür.
2. Kaydolur; giriş otomatik yapılır.
3. 10 soruluk seviye testini çözer; seviyesi kaydedilir.
4. Masa'da önerilen ilk testi açar.
5. Her cevapta geri bildirim alır; yanlış yaptığı kelimeler defterine düşer.
6. Sonuç ekranında "Defterine 3 kelime eklendi" yazar. Ertesi gün Masa'da bu kelimelerin tekrar zamanı geldiği görünür.

**Test ekranının anatomisi**

- Üstte etiket satırı (`SAHNE · B1 · 3/8`), sağda "Dinle" düğmesi ve klavye kısayolu ipucu.
- Ortada sahne tarifi (italik), konuşmacı satırları ve boşluklu cümle.
- Altında A–E harf rozetli 5 şık satırı. 1–5 veya A–E tuşlarıyla seçilir.
- Cevaptan sonra seçilen ve doğru şık işaretlenir, altta panel açılır: "Neden?" açıklaması, açılır "Diğer şıklar neden olmaz?" listesi ve kelime kartı.
- Kelime kartında kelime, okunuş, Türkçe anlam, örnek cümle ve "Deftere ekle" bulunur.
- Enter sonraki soruya geçer. Esc testten çıkar; ilerleme kaybolmaz.
- Mobilde şıklar başparmağın eriştiği alt bölgededir, geri bildirim paneli alttan açılır.

## Ek özellikler ve yenilikler

Testlerin ötesinde uygulamayı ayıran şey, yanlışların boşa gitmemesidir: her yanlış bir kelimeyi deftere taşır, defter de aralıklı tekrarla geri getirir. Aşağıdaki özelliklerin çoğu ücretsiz tarayıcı özellikleriyle yapılır; dış servis gerektirmez.

| Özellik | Ne yapar | Faz |
| --- | --- | --- |
| Şık dengesi denetçisi | Soru dosyalarını kurallara göre denetler, CI'da çalışır | 1 |
| "Diğer şıklar neden olmaz?" | Her yanlış şıkkın tek cümlelik açıklaması; yanlış şıktan da öğrenilir | 5 |
| Sesli okuma | Diyalogları Web Speech API ile İngilizce seslendirir; 0,8× ve 1× hız | 5 |
| Klavyeyle çözme | 1–5 veya A–E ile seçim, Enter ile ilerleme, `?` ile kısayol listesi | 5 |
| Girişsiz deneme sorusu | Karşılama sayfasında gerçek bir soru; uygulamayı kayıttan önce gösterir | 5 |
| Gece defteri | Koyu tema; sistem ayarını izler | 4 |
| Kelime defteri + aralıklı tekrar | Yanlış kelimeleri biriktirir ve basit SM-2 ile tekrar zamanı belirler | 6 |
| Uyarlamalı seviye testi | A2'den başlar; doğru cevapta seviye yükselir, yanlışta düşer; 10 soruda seviye tahmini | 6 |
| Günlük seri ve ısı haritası | Son 12 haftada her günün çalışma yoğunluğu; hedef tamamlanan gün dolu görünür | 6 |
| Günün kelimesi | Masa'da bir kelime ve kısa köken notu | 6 |
| Beceri dağılımı | Soru türlerine göre doğruluk; en zayıf türden test önerisi | 6 |
| Kurulabilir uygulama (PWA) | Ana ekrana eklenir; defter çevrimdışı okunabilir | Sonra |
| Paylaşılabilir sonuç kartı | Skoru görsel kart olarak paylaşma | Sonra |
| E-posta doğrulama ve şifre sıfırlama | Ücretsiz bir e-posta servisi gerektirir | Sonra |
| Yeni diller | Aynı şemaya `de`, `es` gibi içerik ekleyerek | Sonra |

**Aralıklı tekrar kuralı (basit SM-2)**

- Yeni kelime 1 gün sonra tekrara gelir; başlangıç kolaylık katsayısı (`ease`) 2,5'tir.
- Tekrarda doğru cevap: yeni aralık = eski aralık × `ease` (yukarı yuvarlanarak 1 → 3 → 8 → 20 gün).
- Yanlış cevap: aralık 1 güne döner, `ease` 0,2 azalır (en az 1,3), `lapses` bir artar.
- Aralığı 30 günü geçen kelime "öğrenildi" sayılır ama defterden silinmez.

## Fazlar

İş 8 fazda ilerler ve her faz bir kapı ölçütüyle biter; ölçüt sağlanmadan sonraki faza geçilmez. Bu belgeyi Opus'a verirken her fazı ayrı bir oturumda istemek, bağlamı temiz tutar.

&#91;embedded content: Fazlar · 8 adım, iki sıra, her birinin kapı ölçütü\]

Faz 4'ün görsel kısmı (belirteçler, fontlar, bileşenler) API'ye bağlı olmadığı için Faz 2 ve 3 ile paralel yürüyebilir.

**Faz 0 — Temel kurulum**

- [ ] Klasör yapısı (`backend/`, `frontend/`, `content/`, `scripts/`) ve README
- [ ] uv ile Python 3.12 projesi: FastAPI, SQLAlchemy, asyncpg, Alembic, pydantic-settings, PyJWT, pwdlib\[argon2\]
- [ ] pnpm ile SvelteKit + TypeScript; adapter-static; Vite proxy `/api` → `localhost:8000`
- [ ] `.gitignore`, `.env.example`, `scripts/generate_secrets.py`
- [ ] `docker-compose.yml` ile yerel Postgres 16
- [ ] Makefile: `make dev`, `make test`, `make lint`, `make content-check`
- [ ] pre-commit: ruff, ruff-format, gitleaks
- [ ] GitHub Actions iskeleti

Kapı: Temiz bir klonda `make dev` backend'i ve arayüzü açar, `/api/v1/health` 200 döner, CI yeşildir.

**Faz 1 — Veri modeli ve içerik hattı**

- [ ] SQLAlchemy modelleri (Tablolar bölümündeki 11 tablo)
- [ ] İlk Alembic göçü; tek doğru şık için kısmi benzersiz indeks
- [ ] YAML içerik şeması (Pydantic modelleri)
- [ ] `defter content check`: 8 kural ve banka geneli denge raporu
- [ ] `defter content import`: `slug` ve `version`'a göre güncelleyen, tekrar çalıştırılabilir yükleme
- [ ] 2 örnek test (A2, B1) ve 30 kelimelik `words.yaml`
- [ ] Neon projesi; `main` ve `dev` dalları

Kapı: Örnek içerik denetimden geçer; iki kez yüklendiğinde veri çoğalmaz. Bilerek 6 şıklı yazılmış bir soru CI'ı kırmızıya çevirir.

**Faz 2 — Kimlik doğrulama**

- [ ] `register`, `login`, `refresh`, `logout`, `logout-all`, `session` uç noktaları
- [ ] Çerez yardımcıları; tüm süreler `.env`'den
- [ ] Yenileme rotasyonu, mutlak 7 gün sınırı, çalıntı tespiti
- [ ] CSRF ara katmanı (çift gönderim + `Origin` kontrolü)
- [ ] Giriş deneme sınırı
- [ ] Güvenlik başlıkları: CSP, `Referrer-Policy`, `X-Content-Type-Options`, `frame-ancestors 'none'`
- [ ] Zamanı ileri alan testler (time-machine): 10. dakikadan sonra erişim reddi, 7. günden sonra yenileme reddi, kullanılmış token ile zincir iptali

Kapı: Yukarıdaki üç senaryo dahil auth test paketi yeşildir.

**Faz 3 — Test motoru API**

- [ ] Test listesi ve test detayı
- [ ] Çözüm başlatma, şık karıştırma, `option_order` kaydı
- [ ] Cevap kaydı; geri bildirim ve kelime kartı yanıtı
- [ ] Bitirme: skor ve yanlış kelimeleri deftere ekleme
- [ ] Yarım kalan çözümü sürdürme
- [ ] Sızıntı testi: başlatma ve `GET /attempts/{id}` yanıtlarında `is_correct` ya da `explanation` bulunmaz

Kapı: Bir test baştan sona yalnızca API ile çözülebilir ve sızıntı testi yeşildir.

**Faz 4 — Tasarım sistemi ve arayüz iskeleti**

- [ ] `tokens.css`: renkler, tipografi, boşluklar; açık ve koyu tema
- [ ] Fontsource ile 4 font ve Türkçe karakter test sayfası
- [ ] Temel bileşenler: Button, Input, Card, Tag, OptionRow, ProgressTabs, WordCard, Toast
- [ ] `/_stil` sayfası: bütün bileşenler, bütün durumlar, iki tema
- [ ] API istemcisi: CSRF başlığı, 401'de tek seferlik yenileme, Web Locks, yenileme zamanlayıcısı
- [ ] Giriş ve kayıt sayfaları; korumalı rotalar

Kapı: `/_stil` sayfası iki temada otomatik erişilebilirlik denetiminden (axe) hatasız geçer. Giriş, yenileme ve çıkış döngüsü tarayıcıda çalışır.

**Faz 5 — Test deneyimi**

- [ ] Test listesi ekranı
- [ ] Soru kartı, şıklar, geri bildirim paneli, mürekkep animasyonu
- [ ] Klavye kısayolları ve sesli okuma
- [ ] Sonuç ekranı
- [ ] Karşılama sayfası ve giriş gerektirmeyen deneme sorusu

Kapı: Bir test klavyeyle, fareyle ve 375 px genişlikte sorunsuz çözülür. `prefers-reduced-motion` açıkken animasyon oynamaz.

**Faz 6 — Defter, tekrar ve Masa**

- [ ] Defter API'si ve birim testli SM-2 servisi
- [ ] `/defter` ve `/tekrar` ekranları
- [ ] Uyarlamalı seviye testi
- [ ] Masa: günün kelimesi, seri, ısı haritası, beceri dağılımı, test önerisi
- [ ] Profil: tema, günlük hedef, açık oturumlar, hesap silme

Kapı: Yanlış cevaplanan kelime, saat bir gün ileri alındığında tekrar listesinde görünür.

**Faz 7 — İçerik ve cila**

- [ ] 160 soru (5 seviye × 4 test × 8 soru), hepsi denetimden geçmiş
- [ ] Playwright uçtan uca testi: kayıt → seviye testi → test → defter → tekrar
- [ ] Erişilebilirlik turu: ekran okuyucu etiketleri, odak sırası
- [ ] Lighthouse'ta performans ve erişilebilirlik puanı en az 90
- [ ] README: kurulum, `.env`, içerik ekleme rehberi
- [ ] İsteğe bağlı: Render'a yayın

Kapı: Uçtan uca test ve içerik denetimi yeşildir. README'yi izleyen biri uygulamayı sıfırdan çalıştırabilir.

## Klasör yapısı, güvenlik, test ve CI

Repo tek parçadır: backend, arayüz ve içerik aynı depoda durur ve tek bir CI hattıyla denetlenir.

```text
defter/
├─ backend/
│  ├─ app/
│  │  ├─ main.py            # FastAPI uygulaması; /api/v1 ve derlenmiş arayüz
│  │  ├─ core/              # config, security (JWT, şifre), cookies, csrf, headers
│  │  ├─ db/                # oturum ve taban sınıf
│  │  ├─ models/            # user, token, content, attempt, notebook
│  │  ├─ schemas/           # Pydantic giriş ve çıkış modelleri
│  │  ├─ routers/           # auth, me, tests, attempts, notebook, words, demo
│  │  ├─ services/          # auth, quiz, placement, srs, stats
│  │  └─ cli.py             # defter content check | import
│  ├─ alembic/
│  ├─ tests/
│  └─ pyproject.toml
├─ frontend/
│  ├─ src/
│  │  ├─ lib/api/           # fetch sarmalayıcı, yenileme kilidi
│  │  ├─ lib/components/    # QuestionCard, OptionRow, WordCard, ProgressTabs
│  │  ├─ lib/styles/        # tokens.css, base.css
│  │  └─ routes/            # /, /giris, /kayit, /masa, /testler, /test, /defter, /tekrar, /profil
│  └─ package.json
├─ content/
│  └─ en/
│     ├─ a1/ a2/ b1/ b2/ c1/ # test başına bir YAML
│     └─ words.yaml
├─ scripts/generate_secrets.py
├─ .github/workflows/ci.yml
├─ docker-compose.yml          # yerel Postgres
├─ .env.example
├─ .gitignore
├─ Makefile
└─ README.md
```

**Güvenlik kontrol listesi**

- [ ] `.env` gitignore'da; repoda yalnızca `.env.example` var
- [ ] gitleaks hem pre-commit'te hem CI'da çalışıyor
- [ ] JWT anahtarları 64 baytlık rastgele değer; kısa anahtarla uygulama açılmıyor
- [ ] Şifreler Argon2id ile hash'leniyor; bilinmeyen e-postada sahte doğrulama yapılıyor
- [ ] Giriş deneme sınırı ve tek tip hata mesajı
- [ ] Yenileme token'ı veritabanında yalnızca hash olarak duruyor; rotasyon ve çalıntı tespiti açık
- [ ] CSRF çift gönderim ve `Origin` kontrolü
- [ ] CSP yalnızca kendi kökenine izin veriyor (fontlar da projeye gömülü)
- [ ] Cevap anahtarı sızıntı testi yeşil
- [ ] `/docs` canlıda kapalı
- [ ] Hesap silme bütün kullanıcı verisini siliyor

**Testler**

| Katman | Araç | Kapsam |
| --- | --- | --- |
| Backend birim | pytest | SM-2 hesabı, şık denetçisi, token üretimi |
| Backend API | pytest + httpx + time-machine | Auth senaryoları, test motoru, sızıntı testi |
| Arayüz birim | Vitest | API istemcisinin yenileme ve kilit mantığı |
| Uçtan uca | Playwright | Kayıt → seviye testi → test → defter → tekrar |
| Erişilebilirlik | axe (Playwright içinde) | `/_stil` ve ana ekranlar, iki tema |

**CI (`.github/workflows/ci.yml`)**

1. `secrets`: gitleaks taraması.
2. `backend`: ruff, mypy, pytest; Postgres 16 servis konteyneriyle.
3. `content`: `defter content check`.
4. `frontend`: svelte-check, Vitest, `pnpm build`.
5. `e2e`: önceki işler yeşilse Playwright; yalnızca `main`'e açılan PR'larda.

## Barındırma ve açık kararlar

GitHub kodu saklar ama Python sunucusu çalıştırmaz; GitHub Pages yalnızca statik dosya sunar. Bu yüzden uygulama iki şekilde çalışabilir:

- **Yerelde:** `make dev` ile kendi bilgisayarında. Maliyeti sıfır; veritabanı Neon'da durur.
- **İnternette (isteğe bağlı):** Render'ın ücretsiz web servisi, GitHub reposundan otomatik kurulur. 15 dakika trafik almayan servis uyur ve sonraki istekte uyanması yaklaşık bir dakika sürer ([kaynak](https://render.com/docs/free)). Kişisel bir öğrenme uygulaması için kabul edilebilir.

Arayüzü GitHub Pages'e, API'yi başka bir yere koymak önerilmez. İki farklı alan adında oturum çerezleri üçüncü taraf çerezi sayılır; Safari gibi tarayıcılar bunları engeller ve giriş çalışmaz. Tek servis ve tek köken bu sorunu tamamen ortadan kaldırır.

**Açık kararlar**

- [ ] Uygulamanın adı "Defter" kalsın mı?
- [ ] Veritabanı: Neon (öneri) mi, alışık olduğun Supabase mi?
- [ ] E-posta doğrulama ve şifre sıfırlama ilk sürüme girsin mi? Ücretsiz bir e-posta servisi gerektirir.
- [ ] Opus'un yazacağı 160 sorunun son kontrolünü sen mi yapacaksın?
- [ ] Uygulama internete açılacak mı, yoksa yalnızca yerelde mi çalışacak?

**Kaynaklar**

- [FastAPI — OAuth2 with Password (and hashing), Bearer with JWT tokens](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)
- [Neon — Free plan limits and quotas](https://neon.com/faqs/free-plan-limits-and-quotas)
- [Neon — Free and low-cost managed Postgres services](https://neon.com/faqs/best-free-low-cost-managed-postgres-services)
- [Supabase — Pricing](https://supabase.com/docs/pricing)
- [Supabase — 0.5 GB Database Size per project on Free Plan](https://supabase.com/changelog/33121-relaxing-database-size-limit-on-free-plan-0-5-gb-database-size-per-project)
- [Render — Deploy for Free](https://render.com/docs/free)
