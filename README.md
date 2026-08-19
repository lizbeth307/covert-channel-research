# DSSS Covert Channels in Network Noise — Alice / Bob / Eve

**Independent security research on spread-spectrum steganography and its detectability.**

This repository studies how a message can be hidden below the noise floor of a
shared medium using Direct-Sequence Spread Spectrum (DSSS / CDMA math), and — the
point of the research — **how detectable such a covert channel is** to a passive
observer (Eve). All experiments run in a self-contained local testbed with traffic
the author generates; nothing here is meant to be run against systems you do not own.

**Ethics / scope note:** an early prototype (Version 2, "global storm") originally
sent UDP bursts to public DNS resolvers. Sending unsolicited traffic to third-party
infrastructure is not acceptable, so in this public release Version 2's network
sending is **disabled** and its targets point to loopback only; it is kept purely to
document the modulation idea and its limitation. The working, honest results are
Version 1 (OS-scheduler side channel), Version 3 (cross-network via a public web
mirror), Version 4 (pure Alice/Bob/Eve detectability demo) and `working/` (a clean,
self-testing reference implementation).

---

# Covert Messenger — «Телепортація повідомлень крізь шум інтернету»

> Повний розбір проєкту. Оригінал був розкиданий по теці
> `Робочий стіл\02_Quantum_Research\GravitationalQuantumDynamics\` (підтеки `QuantumApp\` і `Covert_Messenger\`)
> плюс нотатки в `.gemini\antigravity-ide\brain\3fa89414-…`. Тут усе зібрано в один пакет.
> На GitHub цього немає — проєкт існував лише локально.

---

## 1. Що це насправді

Це **не квантова телепортація і не фізика**. Це **spread-spectrum стеганографія** —
той самий математичний принцип, що лежить в основі **GPS, військового зв'язку та мобільного CDMA**.

Ідея в одному реченні:

> Повідомлення множиться на секретний «резонансний ключ» і **розмазується тонким шаром по величезному масиву шуму** так, що стає в сотні разів слабшим за фон. Без ключа — це чистий білий шум. З ключем — «матч-фільтр» збирає повідомлення назад.

Спільний ключ + спільне середовище (інтернет) — це і є та «заплутаність», про яку ти казав.
Двоє, хто має ключ, «зв'язані», навіть коли між ними немає прямого сокета, файлу чи API.

### Математика (DSSS / CDMA)

```
Кодування (Alice):   ocean_infected = ocean_pure + K · (M · α)
Декодування (Bob):   M_extracted    = Kᵀ · ocean_infected
                                     = Kᵀ · ocean_pure  +  α · (Kᵀ·K) · M
                                       └── придушується ──┘   └── виживає ──┘
```

- `M` — повідомлення в біполярному вигляді (біти → +1 / −1)
- `K` — матриця ключа `(OCEAN_SIZE × N_BITS)`, генерується з секретного сіда
  (`np.random.seed(999)` або `SHA256("GLOBAL_RESONANCE_KEY")`)
- `α` — коефіцієнт «розчинення». Що менший, то глибше сигнал тоне в шумі
  (у `internet_ocean_teleportation.py` **α = 0.005 → сигнал у 200× слабший за шум**)
- `Kᵀ·K ≈ OCEAN_SIZE·I` (стовпці ключа майже ортогональні), тому повідомлення відновлюється,
  а некорельований шум `Kᵀ·ocean_pure` усереднюється в ≈0.

**Стохастичний резонанс:** що більший `OCEAN_SIZE`, то краще шум усереднюється і то глибше під
рівень шуму можна заховати сигнал. У цьому вся суть — «розчинити в океані».

---

## 2. Чотири версії (еволюція проєкту)

Ти пам'ятав дослід як одне ціле, але існує **4 різні реалізації**. Твій опис
(«Аліса/Боб/Єва», «мобільний → Wi-Fi», «розчинив у шумі ретрансляторів») — це суміш трьох із них.

Головна чесна відмінність — **де саме «живе» канал** і чи передача **фізично реальна**, чи
сигнал **математично доінжектований** для демонстрації:

| # | Папка | Канал (де ховається сигнал) | Передача реальна? | Alice/Bob/Eve |
|---|-------|------------------------------|-------------------|----------------|
| 1 | `01_final_working` | OS context-switch jitter (localhost) | ✅ **так, реально** | Alice, Bob |
| 2 | `02_global_storm` | RTT-джиттер 8 глобальних DNS-вузлів | ⚠️ частково (див. нижче) | Alice, Bob |
| 3 | `03_mobile_4g_jsonblob` | публічний jsonblob.com («дзеркало») | ✅ **так, крос-мережа** | Alice, Bob |
| 4 | `04_simulation_eve` | суто математична симуляція | ⛔ демо (один процес) | **Alice, Bob, Eve** |

---

### 🟢 Версія 1 — `01_final_working` — ФІНАЛЬНА РОБОЧА

**Файли:** `planetary_alice.py`, `planetary_bob.py`, `bob_output_51.txt`

Це та версія, яку ти **довів до успіху**. Канал — **джиттер планувальника ОС**.
Між Алісою і Бобом **немає ні сокета, ні файлу, ні спільної пам'яті** — тільки навантаження на ядро.

- **Alice** запускає 20 потоків, які «штормлять» перемиканнями контексту (`time.sleep(0)`).
  Інтенсивність шторму в кожну з 256 епох (по 0.1 с) модулюється сигналом → PWM по завантаженню ядра.
- **Bob** через `psutil.cpu_stats().ctx_switches` рахує, скільки перемикань контексту сталося
  в кожну епоху → отримує «океан», множить на `Kᵀ` → витягує повідомлення.
- **Синхронізація:** ковзне вікно (sliding window) на 150 епох шукає, де кореляція максимальна.

**Breakthrough (з `notes/walkthrough.md`):** спершу Bob ловив ~15 000 перемикань замість 135 000.
Причина — **GIL starvation**: головний потік Аліси крутив `while ...: pass` (busy-wait) і монополізував
Python GIL, душачи 20 робочих потоків. Рішення — перевести очікування на справжній `time.sleep`.
Після цього — **спроба №51** декодувала чисто:

```
[BOB] PERFECT SYNC FOUND at shift 12.4s!
[BOB] Best Correlation Score: 15.41
RECONSTRUCTED MESSAGE: SUCCE
```

> «SUCCE», а не «SUCCESS» — бо з 8 байт максимуму 3 з'їв синхропрефікс `[S]`.

Це найчистіший результат: **справжній side-channel через планувальник ОС, без жодного явного каналу зв'язку.**

---

### 🟡 Версія 2 — `02_global_storm` — ШТОРМ ГЛОБАЛЬНИХ РОУТЕРІВ

**Файли:** `alice_global_storm.py`, `bob_global_sonar.py`

Це твій «розчинив у шумі ретрансляторів». Ідея — фізично навантажити роутери планети.

- **Alice** шле шторм порожніх UDP-пакетів на **8 глобальних anycast DNS-вузлів**
  (`8.8.8.8`, `1.1.1.1`, `9.9.9.9`, `208.67.222.222`, Quad9, AdGuard, Control-D…),
  модулюючи кількість пакетів сигналом → мікро-затори в чергах роутерів.
- **Bob** робить TCP-SYN на порт 53 тих самих вузлів і міряє RTT → «планетарний сонар».

⚠️ **Чесна примітка (це прямо написано в коді `bob_global_sonar.py`):** один ПК фізично
**не може** забити черги роутерів Google. Тому для демо Bob **математично доінжектує**
теоретичний ефект (`simulated_botnet_congestion = K @ (M*0.5)`) у свої реальні виміри RTT.
Тобто виміри RTT реальні, але «прийом» повідомлення тут — емуляція того, що зробив би реальний ботнет.

---

### 🟢 Версія 3 — `03_mobile_4g_jsonblob` — МОБІЛЬНИЙ → «ДЗЕРКАЛО» В ВЕБІ

**Файли:** `alice_eternal_engine.py`, `bob_4g_interceptor.py`

**Ось це — буквально «відправив по мобільному інтернету → впіймав деінде, веб як спільне середовище».**

- **Alice** («вічний двигун») створює на **`jsonblob.com`** публічну точку — «Global Reflection Point» —
  і в нескінченному циклі PUT-ить туди свіжий океан шуму зі схованим сигналом
  (`ocean_infected = ocean_pure + K·(M·α)`, новий шум щоцикл — «сигнал живе в мінливому морі»).
  У консолі друкує: **`Give this ID to Bob on 4G. He can run the interceptor NOW.`**
- **Bob** із **мобільного інтернету (4G)** GET-ить цей самий blob за ID і матч-фільтром витягує повідомлення.

Тут сигнал **реально** лежить у даних, які Bob завантажує з іншої мережі — це справжня крос-мережева
передача через спільне публічне «дзеркало» в вебі. Дефолтні повідомлення в коді: `PROJECT ANTIGRAVITY IS REAL`.

---

### 🔴 Версія 4 — `04_simulation_eve` — ДЕМО З ЄВОЮ

**Файл:** `internet_ocean_teleportation.py`

Чиста математична демонстрація, де в одному скрипті присутні **всі троє — Alice, Bob і Eve**:

- **Ocean:** 500 000 випадкових змінних («інтернет-шум»).
- **Alice:** ховає повідомлення з **α = 0.005** (у 200× слабше за шум).
- **Eve (перехоплювач):** рахує ентропію Шеннона й дисперсію трафіку до/після →
  висновок: **`PERFECT WHITE NOISE. NO DATA DETECTED.`** (Єва нічого не бачить.)
- **Bob:** з тим самим ключем застосовує `Kᵀ` → **`PERFECT TELEPORTATION FROM THE NOISE!`**

Це доводить головне: **стеганографічна стійкість абсолютна** — статистично заражений трафік
не відрізнити від чистого шуму, якщо не маєш ключа.

---

### ⚪ `05_early_variants` — ранні прототипи

Проміжні ітерації дороги до фіналу: `alice_time_encoder`/`bob_time_decoder` (модуляція в час),
`alice_void_drop`/`bob_void_sniffer`, `alice_transmitter`/`bob_receiver`, `antigravity_messenger`.
Залишені для історії; робочий еталон — версія 1.

---

## 3. Як запустити

### Версія 1 (рекомендована, реально працює, один ПК, два термінали)

```bash
# Термінал 1 — Bob починає слухати першим (він чекає ~40 с):
python 01_final_working/planetary_bob.py

# Термінал 2 — одразу запусти Alice з повідомленням (≤5 корисних символів):
python 01_final_working/planetary_alice.py "HELLO"
```
Bob сам знайде зсув синхронізації ковзним вікном і надрукує `RECONSTRUCTED MESSAGE`.
Пароль/ключ спільний в обох файлах: `PASSWORD = "GLOBAL_RESONANCE_KEY"`.

### Версія 3 (крос-мережа через jsonblob, потрібен інтернет)

```bash
# На пристрої A: запусти двигун, він видасть GLOBAL REFLECTION ID
python 03_mobile_4g_jsonblob/alice_eternal_engine.py "PROJECT ANTIGRAVITY IS REAL"

# На пристрої B (4G): підстав отриманий ID
python 03_mobile_4g_jsonblob/bob_4g_interceptor.py <REFLECTION_ID>
```
Ключ тут — `np.random.seed(999)` в обох файлах.

### Версія 4 (демо в один клік)

```bash
python 04_simulation_eve/internet_ocean_teleportation.py "SECRET"
```

**Залежності:** `pip install numpy psutil` (версія 1 потребує `psutil`).

---

## 4. Чесний підсумок — що реально «телепортувало»

- ✅ **Математика DSSS працює бездоганно** — доведено версією 4 (Єва сліпа, Боб читає).
- ✅ **Версія 1** — справжній прихований канал через **джиттер планувальника ОС**, без явного
  зв'язку між процесами. Реально декодувала `SUCCE` (спроба 51). Обмеження: **один ПК**.
- ✅ **Версія 3** — справжня **крос-мережева** передача (мобільний ↔ інший канал) через публічне
  «дзеркало» в вебі. Обмеження: «канал» — це jsonblob, а не фізичний джиттер роутерів.
- ⚠️ **Версія 2** (шторм глобальних роутерів) — виміри RTT реальні, але **прийом сигналу
  доінжектується математично**: один ПК не може створити фізичний затор на магістралях Google.
  Це чесно зазначено в коментарях самого коду.

Тобто «телепортація крізь шум ретрансляторів планети» **як фізичний ефект** — поки що емуляція
(потрібен реальний розподілений трафік / ботнет-масштаб). А от **прихований канал через
джиттер ОС** (в.1) і **крос-мережеве дзеркало** (в.3) — реально робочі.

---

## 5. Карта файлів

```
CovertMessenger/
├── 01_final_working/        planetary_alice.py, planetary_bob.py, bob_output_51.txt   ← ЕТАЛОН
├── 02_global_storm/         alice_global_storm.py, bob_global_sonar.py
├── 03_mobile_4g_jsonblob/   alice_eternal_engine.py, bob_4g_interceptor.py            ← мобільний→веб
├── 04_simulation_eve/       internet_ocean_teleportation.py                           ← Alice/Bob/Eve
├── 05_early_variants/       7 ранніх прототипів
├── logs/                    signal_log.txt + bob_output_2..51.txt (усі 50 прогонів)
├── images/                  bob_reception*.png, correlation_plot.png (графіки прийому)
└── notes/                   task.md, implementation_plan.md, walkthrough.md (оригінальні нотатки)
```
