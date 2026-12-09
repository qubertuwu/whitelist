<div align="center">

# 🏳️ Gh0st_WhiteList 🏳️

**Элитный агрегатор проверенных VPN-конфигураций**

![GitHub last commit](https://img.shields.io/github/last-commit/qubertuwu/whitelist?style=for-the-badge&color=800080)
![GitHub repo size](https://img.shields.io/github/repo-size/qubertuwu/whitelist?style=for-the-badge&color=800080)
![Update](https://img.shields.io/badge/Update-Every%20Hour-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Online-brightgreen?style=for-the-badge)

---

### ⚡ Текущий статус сети

| Параметр | Статус |
| :--- | :--- |
| **Всего серверов** | ![Servers](https://img.shields.io/badge/dynamic/json?color=brightgreen&label=Online&query=%24.count&url=https%3A%2F%2Fraw.githubusercontent.com%2Fqubertuwu%2Fwhitelist%2Fmain%2Fstatus.json) |
| **Средний Ping** | ~150–250 мс (оптимизировано для РФ) |
| **Проверка на доступность** | ✅ Каждые 60 минут |

---

### 🌐 Ссылка на подписку (Subscription)

```
https://raw.githubusercontent.com/qubertuwu/whitelist/main/list.txt
```

---

## 🛠️ Инструкции по настройке

### 🤖 v2rayNG (Android)

| Шаг | Действие |
| :--- | :--- |
| **1** | Скопируйте ссылку на подписку выше |
| **2** | Меню (три полоски) ➔ **Группы подписок** |
| **3** | Нажмите **+** ➔ Имя: `Gh0st` \| URL: вставьте ссылку |
| **4** | Главный экран ➔ Три точки ➔ **Обновить подписку** |

### ⚡ Hiddify / Happ (все платформы)

| Шаг | Действие |
| :--- | :--- |
| **1** | Нажмите **Новый профиль** (или **+**) |
| **2** | Выберите **Добавить из URL** (Add from URL) |
| **3** | Вставьте ссылку и нажмите **Добавить** |
| **4** | Выберите любой сервер из списка `Gh0st_WhiteList` |

### 🍎 V2Box / Shadowrocket (iOS)

| Шаг | Действие |
| :--- | :--- |
| **1** | Вкладка **Configs** ➔ Нажмите **+** в углу |
| **2** | Выберите **Add Subscription** |
| **3** | Имя: `Gh0st` ➔ URL: вставьте ссылку |
| **4** | Нажмите **Update** (круговая стрелка) |

---

## 💎 Почему наш лист лучше?

> [!IMPORTANT]
> Мы не просто собираем ссылки — мы их **фильтруем**.

- **Чистка:** автоматическое удаление нерабочих узлов каждые 60 минут.
- **Порядок:** все сервера имеют флаг страны и порядковый номер.
- **Скорость:** в список попадают только сервера с быстрым TCP-откликом.

---

### 🤖 Наш Telegram-канал

Следите за обновлениями и получайте свежие конфиги:
[👉 ПЕРЕЙТИ В TELEGRAM](https://t.me/whitelistGh0st)

---

### 📂 Структура репозитория

| Файл | Назначение |
| :--- | :--- |
| `list.txt` | Готовая подписка (обновляется автоматически) |
| `status.json` | Счётчик живых серверов для бейджей |
| `.github/workflows/main.yml` | Ежечасный сбор, проверка и публикация конфигов |
| `index.html` | Страница-редирект для [Happ](https://qubertuwu.github.io/whitelist/) |

---

<p align="center">
  <i>Проект создан для обеспечения свободного доступа к информации.<br>
  Обновляется автоматически каждый час.</i>
</p>

</div>
