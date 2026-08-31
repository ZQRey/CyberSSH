"""
Comprehensive Internationalization (i18n) module for CyberSSH.
Supports English (en), Russian (ru), and Kazakh (kk) across all:
- UI labels and headers
- Placeholders
- Dynamic error and validation messages
- Ping and connection statuses
- Toast notifications and modal prompts
"""
from typing import Dict, Any

LANGUAGES = {
    "en": "English",
    "ru": "Русский",
    "kk": "Қазақша"
}

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    # App & Title Bar
    "app_title": {
        "en": "CYBER // SSH — QUANTUM CONNECTION MANAGER",
        "ru": "CYBER // SSH — КВАНТОВЫЙ МЕНЕДЖЕР SSH",
        "kk": "CYBER // SSH — КВАНТТЫҚ SSH БАСҚАРУШЫСЫ"
    },
    "theme_label": {
        "en": "🎨 THEME:",
        "ru": "🎨 ТЕМА:",
        "kk": "🎨 ТАҚЫРЫП:"
    },
    "lang_label": {
        "en": "🌐 LANG:",
        "ru": "🌐 ЯЗЫК:",
        "kk": "🌐 ТІЛ:"
    },
    "key_active": {
        "en": "🔑 SSH KEY: ACTIVE",
        "ru": "🔑 SSH КЛЮЧ: АКТИВЕН",
        "kk": "🔑 SSH КІЛТ: БЕЛСЕНДІ"
    },
    "ping_all": {
        "en": "⚡ PING ALL",
        "ru": "⚡ ПИНГ ВСЕХ",
        "kk": "⚡ БАРЛЫҒЫН ПИНГТЕУ"
    },

    # Sidebar & Search
    "search_placeholder": {
        "en": "🔍 Filter servers, tags, hosts...",
        "ru": "🔍 Поиск серверов, тегов, хостов...",
        "kk": "🔍 Серверлерді, тегтерді, хосттарды іздеу..."
    },
    "all_groups": {
        "en": "All Groups",
        "ru": "Все группы",
        "kk": "Барлық топтар"
    },
    "add_server_btn": {
        "en": "+ ADD NEW SERVER",
        "ru": "+ ДОБАВИТЬ СЕРВЕР",
        "kk": "+ ЖАҢА СЕРВЕР ҚОСУ"
    },

    # Server Card
    "btn_connect": {
        "en": "⚡ CONNECT",
        "ru": "⚡ ПОДКЛЮЧИТЬСЯ",
        "kk": "⚡ ҚОСЫЛУ"
    },
    "btn_ping": {
        "en": "PING",
        "ru": "ПИНГ",
        "kk": "ПИНГ"
    },
    "btn_edit": {
        "en": "EDIT",
        "ru": "ИЗМ.",
        "kk": "ӨЗГЕРТУ"
    },
    "btn_delete": {
        "en": "DEL",
        "ru": "УДАЛ.",
        "kk": "ЖОЮ"
    },
    "status_offline": {
        "en": "OFFLINE",
        "ru": "ОФЛАЙН",
        "kk": "ОФЛАЙН"
    },

    # Snippets & Toolbar
    "snippets_label": {
        "en": "⚡ SNIPPETS:",
        "ru": "⚡ СНИППЕТЫ:",
        "kk": "⚡ СНИППЕТТЕР:"
    },
    "add_snippet_tooltip": {
        "en": "Add Quick Command Snippet",
        "ru": "Добавить быстрый сниппет",
        "kk": "Жылдам команда қосу"
    },

    # Dashboard & Welcome Tab
    "dashboard_tab": {
        "en": "⚡ DASHBOARD",
        "ru": "⚡ ДАШБОРД",
        "kk": "⚡ БАСҚАРУ ПАНЕЛІ"
    },
    "dashboard_title": {
        "en": "⚡ CYBER//SSH TERMINAL GATEWAY",
        "ru": "⚡ ТЕРМИНАЛЬНЫЙ ШЛЮЗ CYBER//SSH",
        "kk": "⚡ CYBER//SSH ТЕРМИНАЛ ШЛЮЗІ"
    },
    "dashboard_sub": {
        "en": "Select a server from the sidebar or click below to launch an interactive SSH session.",
        "ru": "Выберите сервер в сайдбаре или нажмите кнопку ниже для запуска SSH-сессии.",
        "kk": "Бүйірлік тақтадан серверді таңдаңыз немесе сессияны бастау үшін төмендегі батырманы басыңыз."
    },
    "feature_1": {
        "en": "🔐 <b>Automated ED25519 SSH Key Management</b> — Auto-created with optional passphrase in <code>%USERPROFILE%\\.ssh</code>",
        "ru": "🔐 <b>Автоматическое управление ED25519</b> — Создание с поддержкой пароля (passphrase) в <code>%USERPROFILE%\\.ssh</code>",
        "kk": "🔐 <b>Автоматты ED25519 кілт басқару</b> — <code>%USERPROFILE%\\.ssh</code> ішінде құпиясөзбен жасау"
    },
    "feature_2": {
        "en": "🚀 <b>Smart Key Deployment</b> — Automatic <code>authorized_keys</code> installation on first password auth",
        "ru": "🚀 <b>Умный автодеплой ключа</b> — Установка в <code>authorized_keys</code> при первом вводе пароля",
        "kk": "🚀 <b>Ақылды кілт орнату</b> — Бірінші құпиясөз енгізуде <code>authorized_keys</code>-ке автоматты жүктеу"
    },
    "feature_3": {
        "en": "⚡ <b>Futuristic ANSI Terminal & Themes</b> — TrueColor RGB, responsive PTY, and instant Theme Switcher",
        "ru": "⚡ <b>Футуристический ANSI терминал</b> — TrueColor RGB, вкладки, темы оформления и горячие клавиши",
        "kk": "⚡ <b>Футуристік ANSI терминалы</b> — TrueColor RGB, қойындылар, тақырыптар және жылдам пернелер"
    },
    "feature_4": {
        "en": "📊 <b>Real-Time Ping Monitor</b> — Asynchronous latency checking and server health fleet view",
        "ru": "📊 <b>Мониторинг доступности</b> — Асинхронный замер задержки в миллисекундах для всех серверов",
        "kk": "📊 <b>Қолжетімділік мониторингі</b> — Барлық серверлердің желілік кідірісін асинхронды өлшеу"
    },
    "btn_quick_add": {
        "en": "+ CONFIGURE NEW SERVER",
        "ru": "+ ДОБАВИТЬ НОВЫЙ СЕРВЕР",
        "kk": "+ ЖАҢА СЕРВЕРДІ БАПТАУ"
    },

    # Status Bar
    "sessions_status": {
        "en": "SESSIONS: {count} ACTIVE",
        "ru": "СЕССИИ: {count} АКТИВНО",
        "kk": "СЕССИЯЛАР: {count} БЕЛСЕНДІ"
    },
    "key_status": {
        "en": "KEY: {type}",
        "ru": "КЛЮЧ: {type}",
        "kk": "КІЛТ: {type}"
    },
    "monitor_status": {
        "en": "PING MONITOR: READY",
        "ru": "МОНИТОР: ГОТОВ",
        "kk": "МОНИТОР: ДАЙЫН"
    },

    # Dialogs: Add/Edit Server
    "dlg_add_node_title": {
        "en": "// CONFIGURE NEW SSH NODE",
        "ru": "// НАСТРОЙКА НОВОГО SSH СЕРВЕРА",
        "kk": "// ЖАҢА SSH СЕРВЕРІН БАПТАУ"
    },
    "dlg_edit_node_title": {
        "en": "// EDIT SSH NODE",
        "ru": "// РЕДАКТИРОВАНИЕ SSH СЕРВЕРА",
        "kk": "// SSH СЕРВЕРІН ӨҢДЕУ"
    },
    "lbl_conn_name": {
        "en": "Connection Name / Label:",
        "ru": "Имя подключения / Метка:",
        "kk": "Қосылым атауы / Белгісі:"
    },
    "lbl_host": {
        "en": "Host / IP Address:",
        "ru": "Хост / IP-адрес:",
        "kk": "Хост / IP-мекенжайы:"
    },
    "lbl_port": {
        "en": "SSH Port:",
        "ru": "SSH Порт:",
        "kk": "SSH Порты:"
    },
    "lbl_user": {
        "en": "Username:",
        "ru": "Имя пользователя:",
        "kk": "Пайдаланушы аты:"
    },
    "lbl_group": {
        "en": "Group / Category:",
        "ru": "Группа / Категория:",
        "kk": "Топ / Санат:"
    },
    "lbl_tags": {
        "en": "Tags (comma separated):",
        "ru": "Теги (через запятую):",
        "kk": "Тегтер (үтірмен бөлінген):"
    },
    "lbl_notes": {
        "en": "Notes (Optional):",
        "ru": "Заметки (опционально):",
        "kk": "Ескертпелер (міндетті емес):"
    },
    "btn_badge_color": {
        "en": "BADGE COLOR",
        "ru": "ЦВЕТ БЕЙДЖА",
        "kk": "БЕЛГІ ТҮСІ"
    },
    "btn_test_ping": {
        "en": "⚡ TEST PING",
        "ru": "⚡ ТЕСТ ПИНГА",
        "kk": "⚡ ПИНГ ТЕКСЕРУ"
    },
    "btn_cancel": {
        "en": "CANCEL",
        "ru": "ОТМЕНА",
        "kk": "БОЛДЫРМАУ"
    },
    "btn_save_node": {
        "en": "SAVE NODE",
        "ru": "СОХРАНИТЬ",
        "kk": "САҚТАУ"
    },

    # Placeholders (Task 2)
    "placeholder_conn_name": {
        "en": "e.g. Production Main Gateway",
        "ru": "напр. Основной сервер Production",
        "kk": "мыс. Негізгі Production сервері"
    },
    "placeholder_host": {
        "en": "192.168.1.1 or example.com",
        "ru": "192.168.1.1 или example.com",
        "kk": "192.168.1.1 немесе example.com"
    },
    "placeholder_tags": {
        "en": "gateway, prod, k8s, vpn",
        "ru": "шлюз, прод, k8s, vpn",
        "kk": "шлюз, прод, k8s, vpn"
    },
    "placeholder_notes": {
        "en": "Additional info, server location, credentials hint...",
        "ru": "Дополнительная информация, локация сервера, заметки...",
        "kk": "Қосымша ақпарат, сервер орналасуы, ескертпелер..."
    },
    "placeholder_password": {
        "en": "Enter root/user password",
        "ru": "Введите пароль пользователя",
        "kk": "Пайдаланушы құпиясөзін енгізіңіз"
    },
    "placeholder_key_passphrase": {
        "en": "Enter key passphrase",
        "ru": "Введите пароль SSH-ключа",
        "kk": "SSH-кілттің құпиясөзін енгізіңіз"
    },
    "placeholder_snippet_name": {
        "en": "e.g. Docker Status",
        "ru": "напр. Статус Docker",
        "kk": "мыс. Docker күйі"
    },
    "placeholder_snippet_cmd": {
        "en": "e.g. docker ps -a\n",
        "ru": "напр. docker ps -a\n",
        "kk": "мыс. docker ps -a\n"
    },

    # Dynamic Validation & Errors (Task 2)
    "err_enter_host_first": {
        "en": "Enter host first!",
        "ru": "Сначала укажите хост!",
        "kk": "Алдымен хостты енгізіңіз!"
    },
    "err_validation_title": {
        "en": "Validation Error",
        "ru": "Ошибка валидации",
        "kk": "Тексеру қатесі"
    },
    "err_host_required": {
        "en": "Host / IP Address is required!",
        "ru": "Хост или IP-адрес обязателен для заполнения!",
        "kk": "Хост немесе IP-мекенжайды енгізу міндетті!"
    },
    "err_user_pass_required": {
        "en": "Username and Password cannot be empty.",
        "ru": "Имя пользователя и пароль не могут быть пустыми.",
        "kk": "Пайдаланушы аты мен құпиясөз бос болмауы керек."
    },
    "err_snippet_empty": {
        "en": "Title and Command cannot be empty!",
        "ru": "Название и команда не могут быть пустыми!",
        "kk": "Атауы мен командасы бос болмауы керек!"
    },
    "err_no_active_session": {
        "en": "No active terminal session selected!",
        "ru": "Нет активной терминальной сессии!",
        "kk": "Белсенді терминал сессиясы таңдалмаған!"
    },

    # Dynamic Ping Statuses
    "ping_testing": {
        "en": "Pinging...",
        "ru": "Пинг...",
        "kk": "Пингтелуде..."
    },
    "ping_online": {
        "en": "ONLINE ({lat:.0f} ms)",
        "ru": "ОНЛАЙН ({lat:.0f} мс)",
        "kk": "ОНЛАЙН ({lat:.0f} мс)"
    },
    "ping_offline_timeout": {
        "en": "OFFLINE / TIMEOUT",
        "ru": "ОФЛАЙН / ТАЙМАУТ",
        "kk": "ОФЛАЙН / УАҚЫТЫ ӨТТІ"
    },

    # Toast Notifications
    "toast_server_added": {
        "en": "Server '{name}' added successfully",
        "ru": "Сервер '{name}' успешно добавлен",
        "kk": "'{name}' сервері сәтті қосылды"
    },
    "toast_server_updated": {
        "en": "Server '{name}' configuration updated",
        "ru": "Настройки сервера '{name}' обновлены",
        "kk": "'{name}' серверінің баптаулары жаңартылды"
    },
    "toast_server_deleted": {
        "en": "Server '{name}' deleted",
        "ru": "Сервер '{name}' удален",
        "kk": "'{name}' сервері жойылды"
    },
    "toast_snippet_added": {
        "en": "Snippet '{name}' added",
        "ru": "Сниппет '{name}' добавлен",
        "kk": "'{name}' сниппеті қосылды"
    },
    "toast_connecting_key": {
        "en": "Connecting to {user}@{host}:{port} via SSH key...",
        "ru": "Подключение к {user}@{host}:{port} по SSH-ключу...",
        "kk": "{user}@{host}:{port} серверіне SSH-кілтпен қосылу..."
    },
    "toast_session_activated": {
        "en": "SSH session activated ({user}@{host})",
        "ru": "SSH сессия активирована ({user}@{host})",
        "kk": "SSH сессиясы іске қосылды ({user}@{host})"
    },
    "toast_deploying_key": {
        "en": "Authenticating & deploying SSH key to server...",
        "ru": "Авторизация и деплой SSH-ключа на сервер...",
        "kk": "Авторизация және серверге SSH-кілтті орнату..."
    },
    "toast_deploy_success": {
        "en": "SSH key successfully installed on server & session activated!",
        "ru": "SSH ключ успешно загружен на сервер и сессия активирована!",
        "kk": "SSH-кілт серверге сәтті орнатылды және сессия қосылды!"
    },
    "toast_conn_canceled": {
        "en": "Connection canceled by user",
        "ru": "Подключение отменено пользователем",
        "kk": "Қосылу пайдаланушымен тоқтатылды"
    },
    "toast_conn_error": {
        "en": "Connection error: {err}",
        "ru": "Ошибка подключения: {err}",
        "kk": "Қосылу қатесі: {err}"
    },
    "toast_deploy_error": {
        "en": "Failed to deploy SSH key: {err}",
        "ru": "Не удалось развернуть ключ: {err}",
        "kk": "SSH-кілтті орнату мүмкін болмады: {err}"
    },
    "toast_new_key_generated": {
        "en": "New ED25519 keypair generated & saved in %USERPROFILE%\\.ssh",
        "ru": "Новая ключевая пара ED25519 успешно сгенерирована и сохранена в %USERPROFILE%\\.ssh",
        "kk": "Жаңа ED25519 кілттер жұбы жасалып, %USERPROFILE%\\.ssh ішінде сақталды"
    },

    # Delete Confirmation Dialog
    "dlg_delete_title": {
        "en": "Delete Server",
        "ru": "Удаление сервера",
        "kk": "Серверді жою"
    },
    "dlg_delete_msg": {
        "en": "Are you sure you want to delete server '{name}'?",
        "ru": "Вы уверены, что хотите удалить сервер '{name}'?",
        "kk": "'{name}' серверін жоюға сенімдісіз бе?"
    },

    # Password Prompt Dialog (Key deployment)
    "pwd_dlg_badge": {
        "en": "⚠️ KEY NOT RECOGNIZED // ONE-TIME LOGIN",
        "ru": "⚠️ КЛЮЧ НЕ РАСПОЗНАН // ОДНОКРАТНЫЙ ВХОД",
        "kk": "⚠️ КІЛТ ТАНЫЛМАДЫ // БІР РЕТТІК КІРУ"
    },
    "pwd_dlg_desc": {
        "en": "Remote server <b>{host}:{port}</b> rejected key authentication.<br><br>Enter password once. CyberSSH will automatically install your local <span style='color:#00f3ff;'>ED25519</span> public key to <code>~/.ssh/authorized_keys</code>.<br><small style='color:#8e9cb5;'>* Passwords are never saved to disk.</small>",
        "ru": "Сервер <b>{host}:{port}</b> отклонил вход по ключу.<br><br>Введите пароль однократно. CyberSSH автоматически установит ваш открытый ключ <span style='color:#00f3ff;'>ED25519</span> в <code>~/.ssh/authorized_keys</code>.<br><small style='color:#8e9cb5;'>* Пароль не сохраняется на диске.</small>",
        "kk": "<b>{host}:{port}</b> сервері кілтпен кіруді қабылдамады.<br><br>Құпиясөзді бір рет енгізіңіз. CyberSSH автоматты түрде ашық <span style='color:#00f3ff;'>ED25519</span> кілтіңізді <code>~/.ssh/authorized_keys</code> файлына орнатады.<br><small style='color:#8e9cb5;'>* Құпиясөз дискіде сақталмайды.</small>"
    },
    "lbl_password": {
        "en": "Password:",
        "ru": "Пароль:",
        "kk": "Құпиясөз:"
    },
    "btn_show_pass": {
        "en": "Show Password",
        "ru": "Показать пароль",
        "kk": "Құпиясөзді көрсету"
    },
    "btn_hide_pass": {
        "en": "Hide Password",
        "ru": "Скрыть пароль",
        "kk": "Құпиясөзді жасыру"
    },
    "btn_deploy_connect": {
        "en": "DEPLOY KEY & CONNECT",
        "ru": "РАЗВЕРНУТЬ КЛЮЧ И ВОЙТИ",
        "kk": "КІЛТТІ ОРНАТЫП ҚОСЫЛУ"
    },

    # Passphrase Prompt (When key is encrypted)
    "passphrase_title": {
        "en": "🔐 SSH KEY PASSPHRASE REQUIRED",
        "ru": "🔐 ТРЕБУЕТСЯ ПАРОЛЬ SSH-КЛЮЧА",
        "kk": "🔐 SSH КІЛТІНІҢ ҚҰПИЯСӨЗІ ҚАЖЕТ"
    },
    "passphrase_desc": {
        "en": "The private key <code>{path}</code> is protected with a passphrase. Please enter the passphrase to unlock it:",
        "ru": "Приватный ключ <code>{path}</code> защищён паролем (passphrase). Введите пароль для разблокировки:",
        "kk": "<code>{path}</code> жеке кілті құпиясөзбен қорғалған. Құлыпты ашу үшін құпиясөзді енгізіңіз:"
    },
    "btn_unlock": {
        "en": "UNLOCK & CONNECT",
        "ru": "РАЗБЛОКИРОВАТЬ И ВОЙТИ",
        "kk": "АШЫП ҚОСЫЛУ"
    },

    # Key Manager Dialog
    "km_title": {
        "en": "🔑 CYBER SSH KEY MANAGEMENT",
        "ru": "🔑 УПРАВЛЕНИЕ SSH-КЛЮЧАМИ",
        "kk": "🔑 SSH КІЛТТЕРІН БАСҚАРУ"
    },
    "km_protect_passphrase": {
        "en": "Optional Passphrase Protection (Leave empty for none):",
        "ru": "Защита паролем / Passphrase (оставьте пустым, если не нужен):",
        "kk": "Құпиясөзбен қорғау / Passphrase (қажет болмаса бос қалдырыңыз):"
    },
    "km_passphrase_placeholder": {
        "en": "Enter passphrase for new key",
        "ru": "Введите пароль для нового ключа",
        "kk": "Жаңа кілт үшін құпиясөз"
    },
    "btn_copy_pub": {
        "en": "📋 COPY PUBLIC KEY",
        "ru": "📋 КОПИРОВАТЬ ОТКРЫТЫЙ КЛЮЧ",
        "kk": "📋 АШЫҚ КІЛТТІ КӨШІРУ"
    },
    "btn_open_folder": {
        "en": "📂 OPEN .SSH FOLDER",
        "ru": "📂 ОТКРЫТЬ ПАПКУ .SSH",
        "kk": "📂 .SSH БУМАСЫН АШУ"
    },
    "btn_regen": {
        "en": "🔄 REGENERATE KEYPAIR",
        "ru": "🔄 ПЕРЕГЕНЕРИРОВАТЬ КЛЮЧИ",
        "kk": "🔄 КІЛТТЕРДІ ҚАЙТА ЖАСАУ"
    },
    "btn_close": {
        "en": "CLOSE",
        "ru": "ЗАКРЫТЬ",
        "kk": "ЖАБУ"
    },
    "km_regen_confirm_title": {
        "en": "Regenerate ED25519 Keypair?",
        "ru": "Перегенерировать ключевую пару ED25519?",
        "kk": "ED25519 кілттер жұбын қайта жасау керек пе?"
    },
    "km_regen_confirm_msg": {
        "en": "Generating a new ED25519 keypair will replace your existing id_ed25519 files.",
        "ru": "Создание новой ключевой пары ED25519 перезапишет существующие файлы id_ed25519.",
        "kk": "Жаңа ED25519 кілттер жұбын жасау бұрынғы id_ed25519 файлдарының орнын басады."
    },
    "km_regen_enc_note": {
        "en": "\nThe new key will be ENCRYPTED with your entered passphrase.",
        "ru": "\nНовый ключ будет ЗАШИФРОВАН с указанным паролем.",
        "kk": "\nЖаңа кілт енгізілген құпиясөзбен ШИФРЛАНАДЫ."
    },
    "km_regen_noenc_note": {
        "en": "\nThe new key will have NO passphrase.",
        "ru": "\nНовый ключ будет БЕЗ пароля.",
        "kk": "\nЖаңа кілт құпиясөзсіз болады."
    },
    "km_regen_success_title": {
        "en": "Success",
        "ru": "Успешно",
        "kk": "Сәтті"
    },
    "km_regen_success_msg": {
        "en": "New ED25519 keypair generated successfully!",
        "ru": "Новая ключевая пара ED25519 успешно сгенерирована!",
        "kk": "Жаңа ED25519 кілттер жұбы сәтті жасалды!"
    },

    # Terminal Widget
    "btn_clear": {
        "en": "CLEAR",
        "ru": "ОЧИСТИТЬ",
        "kk": "ТАЗАЛАУ"
    },
    "btn_disconnect": {
        "en": "DISCONNECT",
        "ru": "ОТКЛЮЧИТЬ",
        "kk": "АЖЫРАТУ"
    },
    "ctx_copy": {
        "en": "📋 Copy Selection (Ctrl+Shift+C)",
        "ru": "📋 Копировать выделение (Ctrl+Shift+C)",
        "kk": "📋 Таңдалғанды көшіру (Ctrl+Shift+C)"
    },
    "ctx_paste": {
        "en": "📥 Paste (Ctrl+Shift+V)",
        "ru": "📥 Вставить (Ctrl+Shift+V)",
        "kk": "📥 Қою (Ctrl+Shift+V)"
    },
    "ctx_select_all": {
        "en": "🔍 Select All",
        "ru": "🔍 Выделить всё",
        "kk": "🔍 Барлығын таңдау"
    },
    "ctx_clear": {
        "en": "🧹 Clear Screen",
        "ru": "🧹 Очистить экран",
        "kk": "🧹 Экранды тазалау"
    },

    # --- Previously unlocalised strings (fixes #24-#30) ---
    "passphrase_label": {
        "en": "Passphrase:",
        "ru": "Парольная фраза:",
        "kk": "Парольдік тіркес:"
    },
    "km_pub_key_label": {
        "en": "OpenSSH Public Key (id_ed25519.pub):",
        "ru": "Публичный ключ OpenSSH (id_ed25519.pub):",
        "kk": "OpenSSH ашық кілті (id_ed25519.pub):"
    },
    "snippet_add_window_title": {
        "en": "NEW COMMAND SNIPPET",
        "ru": "НОВЫЙ СНИППЕТ КОМАНДЫ",
        "kk": "ЖАҢА КОМАНДА СНИППЕТІ"
    },
    "snippet_add_header": {
        "en": "⚡ ADD QUICK COMMAND SNIPPET",
        "ru": "⚡ ДОБАВИТЬ БЫСТРЫЙ СНИППЕТ",
        "kk": "⚡ ЖЫЛДАМ КОМАНДА ҚОСУ"
    },
    "snippet_name_label": {
        "en": "Snippet Title / Button Label:",
        "ru": "Заголовок / Надпись кнопки:",
        "kk": "Тақырып / Батырма белгісі:"
    },
    "snippet_cmd_label": {
        "en": "Shell Command:",
        "ru": "Shell команда:",
        "kk": "Shell команда:"
    },
    "btn_add_snippet": {
        "en": "+ ADD SNIPPET",
        "ru": "+ ДОБАВИТЬ СНИППЕТ",
        "kk": "+ СНИППЕТ ҚОСУ"
    },

    # --- Error messages for retry / host key (fixes #10, #11) ---
    "err_too_many_passphrase_attempts": {
        "en": "Too many failed passphrase attempts. Connection aborted.",
        "ru": "Слишком много неверных попыток. Подключение отменено.",
        "kk": "Тым көп сәтсіз әрекет. Қосылым тоқтатылды."
    },
    "host_key_title": {
        "en": "⚠️ UNKNOWN HOST KEY",
        "ru": "⚠️ НЕИЗВЕСТНЫЙ КЛЮЧ ХОСТА",
        "kk": "⚠️ БЕЛГІСІЗ ХОСТ КІЛТІ"
    },
    "host_key_msg": {
        "en": "Connecting to {host} for the first time.\n\nKey type:     {key_type}\nFingerprint:  {fingerprint}\n\nDo you trust this host and want to connect?",
        "ru": "Первое подключение к {host}.\n\nТип ключа:      {key_type}\nОтпечаток:     {fingerprint}\n\nДоверяете этому хосту и хотите подключиться?",
        "kk": "{host} хостына бірінші рет қосылу.\n\nКілт түрі:     {key_type}\nТаңба:        {fingerprint}\n\nОсы хостқа сенесіз бе?"
    },
    "btn_trust_host": {
        "en": "✓ Trust & Connect",
        "ru": "✓ Доверять и подключиться",
        "kk": "✓ Сенімді және қосылу"
    },
    "toast_ssh_deploy_success": {
        "en": "SSH key deployed and session activated!",
        "ru": "SSH ключ развёрнут, сессия активирована!",
        "kk": "SSH кілті орнатылды, сессия белсендірілді!"
    },
    "toast_ssh_connecting_async": {
        "en": "Connecting to {user}@{host}:{port}...",
        "ru": "Подключение к {user}@{host}:{port}...",
        "kk": "{user}@{host}:{port} қосылуда..."
    },

    # --- RDP Functionality ---
    "protocol_label": {
        "en": "Protocol:",
        "ru": "Протокол:",
        "kk": "Хаттама:"
    },
    "proto_ssh": {
        "en": "⚡ SSH (Terminal)",
        "ru": "⚡ SSH (Терминал)",
        "kk": "⚡ SSH (Терминал)"
    },
    "proto_rdp": {
        "en": "🖥️ RDP (Remote Desktop)",
        "ru": "🖥️ RDP (Удаленный рабочий стол)",
        "kk": "🖥️ RDP (Қашықтағы жұмыс үстелі)"
    },
    "lbl_domain": {
        "en": "Domain (Optional):",
        "ru": "Домен (опционально):",
        "kk": "Домен (міндетті емес):"
    },
    "lbl_rdp_password": {
        "en": "Password (Optional / will prompt if blank):",
        "ru": "Пароль (опционально / будет запрошен):",
        "kk": "Құпиясөз (міндетті емес / сұралады):"
    },
    "lbl_rdp_mode": {
        "en": "RDP Display Mode:",
        "ru": "Режим отображения RDP:",
        "kk": "RDP көрсету режимі:"
    },
    "rdp_mode_embed": {
        "en": "Tab (Embedded in CyberSSH)",
        "ru": "Вкладка (внутри CyberSSH)",
        "kk": "Қойынды (CyberSSH ішінде)"
    },
    "rdp_mode_external": {
        "en": "External Window (mstsc.exe)",
        "ru": "Внешнее окно (mstsc.exe)",
        "kk": "Сыртқы терезе (mstsc.exe)"
    },
    "rdp_btn_smart_sizing": {
        "en": "SMART SIZING",
        "ru": "АВТОМАСШТАБ",
        "kk": "АВТОМАСШТАБ"
    },
    "rdp_btn_cad": {
        "en": "CTRL+ALT+DEL",
        "ru": "CTRL+ALT+DEL",
        "kk": "CTRL+ALT+DEL"
    },
    "rdp_btn_fullscreen": {
        "en": "FULLSCREEN",
        "ru": "НА ВЕСЬ ЭКРАН",
        "kk": "ТОЛЫҚ ЭКРАН"
    },
    "rdp_disconnected_msg": {
        "en": "RDP session disconnected (code: {code})",
        "ru": "RDP сессия отключена (код: {code})",
        "kk": "RDP сессиясы ажыратылды (код: {code})"
    },
    "rdp_connecting_toast": {
        "en": "Connecting via RDP to {user}@{host}:{port}...",
        "ru": "RDP подключение к {user}@{host}:{port}...",
        "kk": "RDP арқылы {user}@{host}:{port} қосылуда..."
    },
    "rdp_external_started": {
        "en": "Launched external MSTSC session for {host}:{port}",
        "ru": "Запущена внешняя сессия MSTSC для {host}:{port}",
        "kk": "{host}:{port} үшін сыртқы MSTSC сессиясы іске қосылды"
    },
    "rdp_activex_unavailable": {
        "en": "Microsoft RDP ActiveX Control is not available on this system. Falling back to external mstsc.exe.",
        "ru": "Microsoft RDP ActiveX недоступен в системе. Переключение на внешний mstsc.exe.",
        "kk": "Microsoft RDP ActiveX жүйеде қолжетімді емес. Сыртқы mstsc.exe-ге ауысу."
    },

    # --- Snippets Manager Dialog ---
    "manage_snippets_tooltip": {
        "en": "Manage Quick Snippets (Edit / Delete / Add)",
        "ru": "Управление сниппетами (Редактирование / Удаление / Добавление)",
        "kk": "Сниппеттерді басқару (Өңдеу / Жою / Қосу)"
    },
    "btn_add_snippet_bar": {
        "en": "+ ADD",
        "ru": "+ ДОБАВИТЬ",
        "kk": "+ ҚОСУ"
    },
    "btn_manage_snippets_bar": {
        "en": "⚙ MANAGE",
        "ru": "⚙ УПРАВЛЕНИЕ",
        "kk": "⚙ БАСҚАРУ"
    },
    "snippet_mgr_title": {
        "en": "// COMMAND SNIPPETS MANAGER",
        "ru": "// МЕНЕДЖЕР СНИППЕТОВ КОМАНД",
        "kk": "// КОМАНДА СНИППЕТТЕРІ МЕНЕДЖЕРІ"
    },
    "snippet_mgr_header": {
        "en": "⚡ COMMAND SNIPPETS CONTROL PANEL",
        "ru": "⚡ ПАНЕЛЬ УПРАВЛЕНИЯ СНИППЕТАМИ",
        "kk": "⚡ СНИППЕТТЕРДІ БАСҚАРУ ПАНЕЛІ"
    },
    "btn_save_snippet": {
        "en": "✓ SAVE CHANGES",
        "ru": "✓ СОХРАНИТЬ",
        "kk": "✓ САҚТАУ"
    },
    "btn_new_snippet": {
        "en": "+ NEW SNIPPET",
        "ru": "+ НОВЫЙ СНИППЕТ",
        "kk": "+ ЖАҢА СНИППЕТ"
    },
    "confirm_del_snippet_title": {
        "en": "Delete Snippet",
        "ru": "Удаление сниппета",
        "kk": "Сниппетті жою"
    },
    "confirm_del_snippet_msg": {
        "en": "Are you sure you want to delete snippet '{name}'?",
        "ru": "Вы уверены, что хотите удалить сниппет '{name}'?",
        "kk": "'{name}' сниппетін жоюға сенімдісіз бе?"
    },
    "toast_snippet_updated": {
        "en": "Snippet '{name}' updated successfully!",
        "ru": "Сниппет '{name}' успешно обновлен!",
        "kk": "'{name}' сниппеті сәтті жаңартылды!"
    },
    "toast_snippet_deleted": {
        "en": "Snippet '{name}' deleted.",
        "ru": "Сниппет '{name}' удален.",
        "kk": "'{name}' сниппеті жойылды."
    },

    # --- Dashboard: Recent Servers & Log Viewer ---
    "recent_servers_header": {
        "en": "🕒 RECENT CONNECTIONS",
        "ru": "🕒 НЕДАВНИЕ ПОДКЛЮЧЕНИЯ",
        "kk": "🕒 СОҢҒЫ ҚОСЫЛЫМДАР"
    },
    "no_recent_servers": {
        "en": "No recent connections yet. Connect to a server from the sidebar to see it here.",
        "ru": "История подключений пуста. Подключитесь к серверу в сайдбаре.",
        "kk": "Қосылымдар тарихы бос. Бүйірлік тақтадан серверге қосылыңыз."
    },
    "btn_view_logs": {
        "en": "📜 APPLICATION LOGS",
        "ru": "📜 ЛОГИ ПРИЛОЖЕНИЯ",
        "kk": "📜 ҚОЛДАНБА ЖУРНАЛДАРЫ"
    },
    "log_viewer_title": {
        "en": "// CYBER//SSH SYSTEM LOGS",
        "ru": "// ЖУРНАЛ СОБЫТИЙ CYBER//SSH",
        "kk": "// CYBER//SSH ОҚИҒАЛАР ЖУРНАЛЫ"
    },
    "btn_refresh_logs": {
        "en": "🔄 REFRESH",
        "ru": "🔄 ОБНОВИТЬ",
        "kk": "🔄 ЖАҢАРТУ"
    },
    "btn_clear_logs": {
        "en": "🧹 CLEAR LOG",
        "ru": "🧹 ОЧИСТИТЬ",
        "kk": "🧹 ТАЗАЛАУ"
    },
    "btn_open_log_folder": {
        "en": "📂 OPEN LOG FOLDER",
        "ru": "📂 ПАПКА С ЛОГАМИ",
        "kk": "📂 ЖУРНАЛ БУМАСЫ"
    },
    "toast_logs_cleared": {
        "en": "Application log cleared.",
        "ru": "Лог-файл приложения очищен.",
        "kk": "Қолданба журналы тазаланды."
    },
    "log_widget_title": {
        "en": "📜 SYSTEM EVENT STREAM",
        "ru": "📜 СИСТЕМНЫЙ ЖУРНАЛ СОБЫТИЙ",
        "kk": "📜 ЖҮЙЕЛІК ОҚИҒАЛАР АҒЫНЫ"
    },
    "log_widget_autoscroll": {
        "en": "Auto-scroll",
        "ru": "Автоскролл",
        "kk": "Автоайналдыру"
    },
    "log_widget_live": {
        "en": "● LIVE",
        "ru": "● LIVE",
        "kk": "● LIVE"
    },
    "log_widget_clear_tooltip": {
        "en": "Clear Log Output",
        "ru": "Очистить журнал",
        "kk": "Журналды тазалау"
    },
    "log_widget_folder_tooltip": {
        "en": "Open Logs Directory in File Explorer",
        "ru": "Открыть папку с логами в проводнике",
        "kk": "Журналдар бумасын файл шолғышында ашу"
    },
    "btn_clear_log_widget": {
        "en": "🧹 CLEAR",
        "ru": "🧹 ОЧИСТИТЬ",
        "kk": "🧹 ТАЗАЛАУ"
    },
    "btn_log_folder_widget": {
        "en": "📂 LOG FOLDER",
        "ru": "📂 ПАПКА ЛОГОВ",
        "kk": "📂 ЖУРНАЛ БУМАСЫ"
    },

    # --- RDP Availability Error Messages ---
    "rdp_err_unreachable_title": {
        "en": "⚠️ RDP CONNECTION REFUSED",
        "ru": "⚠️ ОТКАЗ В RDP ПОДКЛЮЧЕНИИ",
        "kk": "⚠️ RDP ҚОСЫЛЫМЫ ҚАБЫЛДАНБАДЫ"
    },
    "rdp_err_unreachable_msg": {
        "en": "Connection refused: RDP host {host}:{port} is unreachable or RDP service is not running.\n\nPre-flight check failed (TCP timeout or port closed). Check server IP, firewall, and Remote Desktop status.",
        "ru": "Отказ в подключении: RDP сервер {host}:{port} недоступен или служба Remote Desktop отключена.\n\nПроверка доступности не прошла (таймаут TCP или порт закрыт). Проверьте IP, брандмауэр и статус удаленного рабочего стола.",
        "kk": "Қосылым қабылданбады: {host}:{port} RDP сервері қолжетімді емес немесе Remote Desktop қызметі қосылмаған.\n\nТексеру сәтсіз аяқталды (TCP таймауты немесе жабық порт). IP, желілік қорған және қашықтағы жұмыс үстелі күйін тексеріңіз."
    }
}


class I18n:
    """Manages active language and string lookups."""
    _current_lang = "en"

    @classmethod
    def set_language(cls, lang_code: str) -> None:
        if lang_code in LANGUAGES:
            cls._current_lang = lang_code

    @classmethod
    def get_language(cls) -> str:
        return cls._current_lang

    @classmethod
    def t(cls, key: str, **kwargs) -> str:
        """Retrieves localized text by key and formats variables."""
        entry = TRANSLATIONS.get(key, {})
        text = entry.get(cls._current_lang) or entry.get("en") or key
        if kwargs:
            try:
                return text.format(**kwargs)
            except Exception:
                return text
        return text


def t(key: str, **kwargs) -> str:
    """Shorthand translation helper."""
    return I18n.t(key, **kwargs)
