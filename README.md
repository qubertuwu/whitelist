<div align="center">

<img src="assets/banner.svg" alt="Gh0st_WhiteList" width="100%">

<br>

[![Last commit](https://img.shields.io/github/last-commit/qubertuwu/whitelist?style=for-the-badge&labelColor=0d0b1a&color=7c3aed)](https://github.com/qubertuwu/whitelist/commits/main)
[![Nodes](https://img.shields.io/badge/dynamic/json?style=for-the-badge&label=nodes&query=%24.count&url=https%3A%2F%2Fraw.githubusercontent.com%2Fqubertuwu%2Fwhitelist%2Fmain%2Fstatus.json&labelColor=0d0b1a&color=22c55e)](status.json)
[![Update](https://img.shields.io/badge/refresh-every%20hour-0ea5e9?style=for-the-badge&labelColor=0d0b1a)](.github/workflows/update.yml)
[![License](https://img.shields.io/badge/license-MIT-a855f7?style=for-the-badge&labelColor=0d0b1a)](LICENSE)

**Агрегатор проверенных VPN-конфигов с автоматической чисткой каждые 60 минут.**
Собираем `vless` / `vmess` / `trojan` / `ss`, проверяем TCP-отклик и публикуем только то, что реально отвечает.

[**📥 Подписка**](#-подписка) · [**🌐 Дашборд**](https://qubertuwu.github.io/whitelist/) · [**📡 Telegram**](https://t.me/whitelistGh0st)

</div>

---

## 📥 Подписка

```text
https://raw.githubusercontent.com/qubertuwu/whitelist/main/list.txt
```

> [!TIP]
> Ссылка постоянная — просто добавьте её в клиент один раз.
> Список внутри обновляется автоматически, ничего переимпортировать не нужно.

<div align="center">

[![Открыть в Happ](https://img.shields.io/badge/Открыть_в-Happ-7c3aed?style=for-the-badge)](https://qubertuwu.github.io/whitelist/?go=happ)
[![Как подключиться](https://img.shields.io/badge/Как_подключиться-22d3ee?style=for-the-badge)](#-быстрый-старт)

</div>

---

## 🚀 Быстрый старт

| Клиент | Платформа | Где добавить |
| :--- | :--- | :--- |
| **Happ** | Android · iOS · Desktop | `+` → **Add from URL** → вставить ссылку |
| **v2rayNG** | Android | ☰ → **Группы подписок** → `+` → вставить ссылку → ⟳ |
| **Hiddify** | Все платформы | **Новый профиль** → **Добавить из URL** |
| **NekoBox** | Android | ☰ → **Группы** → `+` → **Подписка** |
| **Shadowrocket** | iOS | **Configs** → `+` → **Subscribe** |
| **V2Box** | iOS · macOS | **Configs** → `+` → **Add Subscription** |
| **Streisand** | iOS · macOS | `+` → **Subscription** → вставить ссылку |

<details>
<summary><b>v2rayNG — пошагово</b></summary>

1. Скопируйте ссылку на подписку.
2. Откройте меню **☰** → **Группы подписок**.
3. Нажмите **+**, имя — `Gh0st`, URL — ссылка на подписку.
4. Вернитесь на главный экран → **⋮** → **Обновить подписку**.

</details>

<details>
<summary><b>Happ / Hiddify — пошагово</b></summary>

1. Нажмите **Новый профиль** (или `+`).
2. Выберите **Добавить из URL** (Add from URL).
3. Вставьте ссылку и подтвердите.
4. Выберите любой узел из группы `Gh0st_WhiteList`.

</details>

<details>
<summary><b>Shadowrocket / V2Box — пошагово</b></summary>

1. Вкладка **Configs** → **+**.
2. Выберите **Add Subscription**.
3. Имя — `Gh0st`, URL — ссылка на подписку.
4. Нажмите **Update** (круговая стрелка).

</details>

---

## ⚡ Как это работает

```mermaid
flowchart LR
    A["📚 scripts/sources.txt"] --> B["Сбор ссылок"]
    B --> C["Парсер<br/>vless · vmess · trojan · ss"]
    C --> D["TCP-проба<br/>120 потоков · таймаут 2.5 с"]
    D --> E{"Живых ≥ 10?"}
    E -- "нет" --> X["🛑 Стоп<br/>старый список не трогаем"]
    E -- "да" --> F["Сортировка по пингу<br/>≤ 10 узлов на один хост"]
    F --> G["list.txt + status.json"]
    G --> H["🤖 Автокоммит в main"]
```

1. **Сбор** — читаем источники из [`scripts/sources.txt`](scripts/sources.txt).
2. **Разбор** — вытаскиваем хост и порт из каждой ссылки, отбрасываем мусор.
3. **Проверка** — параллельное TCP-подключение; живёт только то, что ответило.
4. **Отбор** — сортировка по задержке, не более `10` вариантов на один `host:port`
   (разные `fp`/`alpn` одного сервера полезны как обход DPI).
5. **Публикация** — [`list.txt`](list.txt) и [`status.json`](status.json) коммитятся ботом.

> [!IMPORTANT]
> Если живых узлов меньше `10`, сборка **прерывается** и опубликованный список остаётся прежним.
> Подписка никогда не превращается в пустой файл из-за сбоя на стороне источника.

---

## 📊 Статус в реальном времени

| Метрика | Источник |
| :--- | :--- |
| Живых узлов | [`status.json`](status.json) → `count` |
| Средний / лучший пинг | `avg_ping` / `fastest_ping` |
| Протоколы | `protocols` |
| Последнее обновление | `updated` (UTC) |

Живая версия со статистикой, копированием ссылки и кнопкой запуска Happ —
**[qubertuwu.github.io/whitelist](https://qubertuwu.github.io/whitelist/)**.

<a href="https://qubertuwu.github.io/whitelist/">
  <img src="assets/screenshot.png" alt="Дашборд Gh0st_WhiteList" width="100%">
</a>

---

## 🏷️ Именование узлов

```
🇩🇪 Gh0st_WhiteList #1
🇷🇺 Gh0st_WhiteList #2
🌐 Gh0st_WhiteList #3   ← страна не определилась
```

Флаг берётся из оригинального названия конфига, поэтому по нему удобно
ориентироваться в клиенте. Номер — это позиция в отсортированном по пингу списке.

---

## 🗂️ Структура репозитория

```text
whitelist/
├── list.txt                  # готовая подписка (обновляется ботом)
├── status.json               # статистика для бейджей и дашборда
├── index.html                # дашборд + запуск Happ (GitHub Pages)
├── assets/
│   ├── banner.svg            # баннер для README
│   └── screenshot.png        # превью дашборда
├── scripts/
│   ├── build.py              # сборка, проверка и публикация списка
│   └── sources.txt           # список источников конфигов
└── .github/
    ├── workflows/update.yml  # cron: каждый час + ручной запуск
    └── ISSUE_TEMPLATE/       # шаблоны обращений
```

---

## 🧑‍💻 Локальный запуск

Нужен только Python 3.10+ — сторонних зависимостей нет.

```bash
git clone https://github.com/qubertuwu/whitelist.git
cd whitelist
python3 scripts/build.py
```

Скрипт перезапишет `list.txt` и `status.json` в текущей папке.
Чтобы добавить свой источник — допишите URL в `scripts/sources.txt`
(строки, начинающиеся с `#`, игнорируются).

---

## ❓ FAQ

<details>
<summary><b>Подписка пустая или узлов стало меньше</b></summary>

Размер списка зависит от источников: часть конфигов умирает, часть появляется.
Каждый час список пересобирается, поэтому число узлов может меняться.
Если узлов меньше 10, сборка не публикуется и остаётся предыдущая версия.

</details>

<details>
<summary><b>Узел в списке, но интернет не работает</b></summary>

TCP-проверка подтверждает, что порт отвечает, но не гарантирует, что узел
пропускает трафик. Попробуйте соседние узлы того же сервера — у них разные
`fp`, и часть может обходить блокировку лучше.

</details>

<details>
<summary><b>Как часто обновляется список?</b></summary>

Каждый час по cron (`0 * * * *`), плюс вручную через
[Actions → Update subscription](https://github.com/qubertuwu/whitelist/actions/workflows/update.yml).

</details>

<details>
<summary><b>Можно ли добавить свой источник?</b></summary>

Да. Откройте PR с новой строкой в [`scripts/sources.txt`](scripts/sources.txt).
Требование одно: файл должен отдавать plain-text конфиги, по одному в строке.

</details>

---

## ⚠️ Отказ от ответственности

Проект собирает **публично доступные** конфигурации и не является VPN-провайдером.
Мы не гарантируем скорость, стабильность и безопасность сторонних серверов.
Используйте на свой риск и соблюдайте законодательство своей страны.

---

<div align="center">

**[📡 Telegram](https://t.me/whitelistGh0st)** · **[🐙 GitHub](https://github.com/qubertuwu/whitelist)** · **[🌐 Dashboard](https://qubertuwu.github.io/whitelist/)**

<sub>MIT © 2026 qubertuwu · обновляется автоматически</sub>

</div>
