# ⚡ CyberSSH — Quantum SSH Connection Manager & Interactive Terminal for Windows

> **Senior-level Cyberpunk / Sci-Fi Desktop SSH Connection Hub & Interactive Terminal for Windows 10/11.**

![CyberSSH Themes](https://img.shields.io/badge/Themes-Cyan%20%7C%20Purple%20%7C%20Green-00f3ff?style=for-the-badge)
![Languages](https://img.shields.io/badge/Languages-EN%20%7C%20RU%20%7C%20KK-b026ff?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10%2B-00ff66?style=for-the-badge&logo=python)
![PySide6](https://img.shields.io/badge/PySide6-Qt6-ffaa00?style=for-the-badge&logo=qt)
![Security](https://img.shields.io/badge/Keys-ED25519%20%2B%20Passphrase-ff0055?style=for-the-badge)

---

## 🌟 Полный функционал приложения

### 🪟 1. Кастомное Frameless-окно (Cyberpunk HUD Header)
- **Отключение системной рамки ОС:** Чистый футуристический интерфейс без стандартных заголовков Windows.
- **Drag & Drop:** Перетаскивание окна мышью за любую область верхней панели.
- **Управление окном:** Кнопки **Свернуть (`—`)**, **Развернуть/Восстановить (`□`)** и **Закрыть (`✕`)** в правом верхнем углу, а также разворачивание по двойному клику на шапку.

### 📑 2. Многовкладочный терминал SSH (Tabbed Terminal Sessions)
- **Каждая сессия — отдельная вкладка:** Новые подключения открываются внутри единого окна в `QTabWidget` (без открытия лишних окон ОС).
- **Именование и закрытие:** Каждая вкладка отображает целевой сервер (`user@host`) и кнопку быстрого закрытия `✕`.
- **Горячие клавиши:**
  - `Ctrl + Tab` — переключение на следующую вкладку вперед.
  - `Ctrl + Shift + Tab` — переключение на предыдущую вкладку назад.

### 🌐 3. Трехъязычная локализация (EN / RU / KK)
- **Языки интерфейса:**
  - **`English`** (`en` — по умолчанию)
  - **`Русский`** (`ru`)
  - **`Қазақша`** (`kk`)
- **Смена на лету:** Выпадающий список `🌐 LANG:` в шапке окна мгновенно переводит все элементы интерфейса (шапка, сайдбар, карточки серверов, дашборд, диалоговые окна, контекстные меню) без перезапуска приложения.
- **Сохранение в JSON:** Выбранный язык сохраняется в `config.json` в поле `"language": "en"`.

### 🎨 4. Динамическая система тем оформления (Theme Switcher)
- **3 футуристические темы:**
  - **`⚡ Cyberpunk Cyan`** — глубокий темно-синий/черный фон (`#0a0b10`), неоновый циан (`#00f3ff`) и пурпурные акценты.
  - **`🔮 Synthwave Purple`** — темно-фиолетовый фон (`#0d0a14`), неоновый пурпур (`#b026ff`) и неоновый розовый (`#ff007f`).
  - **`🟢 Matrix Green`** — космический черный фон (`#050c07`), матричный неоновый зеленый (`#00ff66`) и кибер-зеленые акценты.
- **Смена на лету:** Переключатель `🎨 THEME:` в шапке окна моментально обновляет стили всех виджетов и палитру открытых терминалов.
- **Идеальный сайдбар:** Область списка серверов полностью прозрачна (`background: transparent !important;`) и адаптируется под любую тему.

### 📱 5. Адаптивная верстка карточек серверов (Responsive Sidebar)
- **Перекомпоновка карточки:**
  - Компактные кнопки `PING`, `EDIT`, `DEL` размещены в отдельной строке.
  - Кнопка **`⚡ CONNECT`** вынесена в нижнюю строку и занимает **100% ширины карточки**, исключая обрезание или смещение при сужении сайдбара.
- **Регулируемый разделитель (`QSplitter`):** Боковую панель можно свободно изменять по ширине (минимальная ширина — `280px`).

### 🔑 6. Автоматическая работа с SSH-ключами и защита Passphrase
- **Проверка ключей:** При запуске проверяет наличие `%USERPROFILE%\.ssh\id_ed25519` (или `id_rsa`).
- **Автогенерация:** Если ключа нет, автоматически создает ключевую пару **ED25519** и сохраняет в `%USERPROFILE%\.ssh\`.
- **Защита паролем (Passphrase):** В диалоге управления ключами доступна опция создания ключа с шифрованием passphrase. При подключении по зашифрованному ключу CyberSSH выводит стильное модальное окно разблокировки.
- **Key Matrix Dialog:** Просмотр отпечатка (`SHA256:...`), копирование публичного ключа в буфер в 1 клик, перегенерация и быстрый переход в папку `.ssh`.

### 🚀 7. Умное подключение и автоматический деплой ключа
- **Key-First подключение:** Первичная попытка входа по локальному ключу `id_ed25519`.
- **Автоматический Fallback:** Если сервер отклоняет ключ:
  1. Выводится диалоговое окно с запросом однократного пароля (по умолчанию логин `root`).
  2. CyberSSH подключается по паролю, создает папку `~/.ssh` (`700`) и файл `~/.ssh/authorized_keys` (`600`), дописывая локальный публичный ключ.
  3. Выводит уведомление: *"SSH ключ успешно загружен на сервер и сессия активирована!"*.
  4. Сессия переключается на постоянную работу по ключу. Пароль на диске **не сохраняется**.

### ⚡ 8. Интегрированный ANSI / VT100 Терминал
- **Движок:** `pyte.HistoryScreen` + аппаратный рендеринг `QPainter`.
- **Цвета:** 16-цветная ANSI палитра (адаптированная под тему), 256 цветов и 24-bit TrueColor RGB.
- **Адаптивный PTY Resize:** Синхронизация строк и столбцов (`cols x rows`) с удаленным сервером при изменении размера окна.
- **Панель сниппетов:** Запуск команд в 1 клик (`htop`, `docker ps`, `df -h`, `free -m`, `journalctl`, `reboot` + добавление своих команд).
- **Масштаб и мышь:** Масштабирование шрифта `A+`/`A-`, выделение текста мышью, копирование/вставка (`Ctrl+Shift+C` / `Ctrl+Shift+V`), контекстное меню.

### 📊 9. Мониторинг доступности серверов (Fleet Latency Ping)
- **Фоновый TCP-пинг:** Неблокирующая проверка доступности SSH-портов с замером задержки в миллисекундах.
- **Визуальные индикаторы:** Пульсирующие неоновые маркеры Online / Offline и бейджи задержки (`15 ms`).

---

## 📂 Структура `config.json`

Конфигурационный файл хранится в `%APPDATA%\CyberSSH\config.json`:

```json
{
  "version": "1.0.0",
  "theme": "cyberpunk_cyan",
  "language": "en",
  "ssh_settings": {
    "default_user": "root",
    "default_port": 22,
    "key_type": "ed25519",
    "key_path": "",
    "auto_push_key": true,
    "connection_timeout": 10,
    "keepalive_interval": 30,
    "auto_ping": true,
    "ping_interval_sec": 30
  },
  "servers": [
    {
      "id": "srv-default-01",
      "name": "Localhost SSH",
      "host": "127.0.0.1",
      "port": 22,
      "user": "root",
      "group": "Local Development",
      "tags": ["local", "test", "dev"],
      "color": "#00f3ff",
      "notes": "Local development SSH gateway",
      "key_path": "",
      "created_at": 1700000000,
      "last_connected": null
    },
    {
      "id": "srv-default-02",
      "name": "CyberCore Gateway",
      "host": "192.168.1.100",
      "port": 22,
      "user": "root",
      "group": "Core Infrastructure",
      "tags": ["gateway", "production", "cybercore"],
      "color": "#b026ff",
      "notes": "Primary cybernetic gateway node",
      "key_path": "",
      "created_at": 1700000000,
      "last_connected": null
    }
  ],
  "snippets": [
    {"name": "System Info", "command": "uname -a && cat /etc/os-release\n", "icon": "info"},
    {"name": "HTop", "command": "htop\n", "icon": "chart"},
    {"name": "Disk Usage", "command": "df -h\n", "icon": "hard-drive"},
    {"name": "Memory", "command": "free -m\n", "icon": "cpu"},
    {"name": "Docker PS", "command": "docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'\n", "icon": "container"},
    {"name": "Sockets", "command": "ss -tulpn\n", "icon": "network"},
    {"name": "Auth Log", "command": "sudo journalctl -u ssh -n 30 --no-pager\n", "icon": "file-text"},
    {"name": "Fast Reboot", "command": "sudo reboot\n", "icon": "power"}
  ],
  "ui_state": {
    "sidebar_collapsed": false,
    "selected_group": "All",
    "last_search_query": ""
  }
}
```

---

## 🛠️ Установка и Запуск

### 1. Требования к системе
- **Операционная система:** Windows 10 / Windows 11 (или Linux/macOS)
- **Python:** 3.10 или выше

### 2. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 3. Запуск приложения
```bash
python run.py
```

### 4. Запуск автоматических тестов
```bash
python tests/test_all.py
python tests/test_gui.py
```

---

## 📂 Структура файлов проекта

```
CyberSSH/
├── app/
│   ├── __init__.py
│   ├── config_manager.py       # Менеджер конфигурации, тем и языков (%APPDATA%\CyberSSH\config.json)
│   ├── i18n.py                 # Локализация (English, Русский, Қазақша)
│   ├── ssh_key_manager.py      # Автогенерация ED25519 с поддержкой passphrase
│   ├── ssh_connector.py        # Paramiko SSH клиент, разблокировка passphrase и автодеплой
│   ├── server_monitor.py       # Асинхронный TCP пинг и замер задержки
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── styles.py           # Темы (Cyan, Purple, Green) и QSS стили
│   │   ├── title_bar.py        # Кастомная Frameless шапка с drag & drop и кнопками управления
│   │   ├── toast.py            # HUD плавающие уведомления
│   │   ├── snippets_bar.py     # Панель быстрых команд-сниппетов
│   │   ├── server_card.py      # Адаптивная карточка сервера с 100% кнопкой CONNECT
│   │   ├── dialogs.py          # Диалоги добавления/редактирования, пароля, passphrase и ключей
│   │   ├── terminal_widget.py  # Интерактивный ANSI VT100 терминал
│   │   └── main_window.py      # Главное окно со сменой тем, языков и табами
│   └── utils/
│       ├── __init__.py
│       └── helpers.py          # Сетевые и системные утилиты
├── tests/
│   ├── test_all.py             # Тесты Config, Keys, I18n, Themes, Pyte
│   └── test_gui.py             # Тест GUI, Frameless-окна и смены языков/тем
├── run.py                      # Точка входа приложения
├── requirements.txt            # Список зависимостей
└── README.md                   # Документация проекта
```
