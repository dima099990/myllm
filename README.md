<p align="center">
  <img src="https://img.shields.io/badge/MyLLM-v1.0.0-blue.svg" alt="MyLLM Version">
  <img src="https://img.shields.io/badge/Python-3.9+-green.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License">
  <img src="https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey.svg" alt="Platform">
</p>

<h1 align="center">🚀 MyLLM</h1>

<p align="center">
  <b>Персональный AI-ассистент для программирования</b><br>
  Клиент-серверная архитектура — запускай LLM на своём ПК, работай с любого устройства
</p>

<p align="center">
  <a href="#быстрый-старт">Быстрый старт</a> •
  <a href="#возможности">Возможности</a> •
  <a href="#установка">Установка</a> •
  <a href="#использование">Использование</a> •
  <a href="#api">API</a> •
  <a href="#архитектура">Архитектура</a>
</p>

---

## ✨ Возможности

- 🧠 **Собственная LLM** — Transformer модель, обученная с нуля
- 💻 **Клиент-сервер** — запускай на ПК, работай с ноутбука/телефона/любого устройства
- 🔐 **API ключи** — безопасная аутентификация
- 📁 **Работа с файлами** — чтение, запись, редактирование удалённо
- 🔄 **Интеграция с Git** — статус, дифф, коммит, пуш
- 🖥️ **Выполнение команд** — запускай команды удалённо
- 💬 **Чат в реальном времени** — WebSocket с streaming
- 🧠 **Умная память** — сохраняет контекст между сессиями
- 🌐 **Удалённый доступ** — работает по локальной сети и через интернет

---

## 🚀 Быстрый старт

### Установка одной строкой

```bash
curl -fsSL https://raw.githubusercontent.com/dima099990/myllm/main/install.sh | bash
```

### Ручная установка

```bash
git clone https://github.com/dima099990/myllm.git
cd myllm
pip install -r requirements.txt
```

---

## 📦 Установка

### Требования

- Python 3.9+
- Git
- pip

### Установка

```bash
# Клонируем репозиторий
git clone https://github.com/dima099990/myllm.git
cd myllm

# Устанавливаем зависимости
pip install -r requirements.txt

# Или используем скрипт установки
chmod +x install.sh
./install.sh
```

### Настройка команд (опционально)

```bash
# Добавляем в PATH для глобального доступа
export PATH="$HOME/.local/bin:$PATH"

# Или устанавливаем глобально
pip install -e .
```

---

## 💡 Использование

### Сервер (на твоём ПК)

```bash
# Запускаем сервер
python3 server/app.py

# Или если установлено глобально
myllm-server

# Вывод:
# ╔══════════════════════════════════════════════╗
# ║  MyLLM Server запущен                       ║
# ║  URL: http://0.0.0.0:8000                   ║
# ║  API Key: sk-abc123xyz...                    ║
# ╚══════════════════════════════════════════════╝
```

### Клиент (на ноутбуке)

```bash
# Подключаемся к серверу
python3 cli/main.py connect http://<IP_ПК>:8000
# Вводим API ключ

# Или если установлено глобально
myllm connect http://<IP_ПК>:8000
```

### Работаем!

```bash
# Интерактивный чат
myllm chat

# Одно сообщение
myllm chat "Создай Python функцию для сортировки списка"

# Чтение файла
myllm read main.py

# Редактирование файла
myllm edit main.py "старый_код" "новый_код"

# Просмотр файлов
myllm files

# Git операции
myllm git status
myllm git commit "fix: исправил баг"

# Выполнение команд
myllm run "pytest"
myllm run "ls -la"
```

---

## 🌐 Удалённый доступ

### Локальная сеть (LAN)

```bash
# Узнаём IP ПК
ip addr show | grep "inet " | grep -v 127.0.0.1

# Подключаемся с ноутбука
myllm connect http://192.168.1.100:8000
```

### Через интернет (DDNS)

1. **Настраиваем DDNS** (No-IP, DuckDNS и т.д.)
2. **Пробрасываем порт 8000** на роутере
3. **Подключаемся**:
   ```bash
   myllm connect https://твой-пк.ddns.net:8000
   ```

### Через VPN (Tailscale)

1. Устанавливаем Tailscale на оба устройства
2. Подключаемся по Tailscale IP:
   ```bash
   myllm connect http://100.x.x.x:8000
   ```

---

## 📡 API Reference

### Аутентификация

| Эндпоинт | Метод | Описание |
|----------|--------|-------------|
| `/api/auth/validate` | GET | Проверка API ключа |
| `/api/auth/generate` | POST | Генерация нового ключа |
| `/api/auth/list` | GET | Список всех ключей |

### Файлы

| Эндпоинт | Метод | Описание |
|----------|--------|-------------|
| `/api/files/tree` | GET | Дерево файлов |
| `/api/files/read` | GET | Чтение файла |
| `/api/files/write` | POST | Запись файла |
| `/api/files/edit` | POST | Редактирование файла |
| `/api/files/search` | GET | Поиск файлов |

### Git

| Эндпоинт | Метод | Описание |
|----------|--------|-------------|
| `/api/git/status` | GET | Git статус |
| `/api/git/diff` | GET | Git дифф |
| `/api/git/commit` | POST | Git коммит |
| `/api/git/push` | POST | Git пуш |
| `/api/git/pull` | POST | Git пул |

### Выполнение

| Эндпоинт | Метод | Описание |
|----------|--------|-------------|
| `/api/exec/run` | POST | Выполнить команду |
| `/api/exec/env` | GET | Переменные окружения |
| `/api/exec/processes` | GET | Список процессов |

### WebSocket

| Эндпоинт | Протокол | Описание |
|----------|----------|-------------|
| `/ws` | WebSocket | Чат в реальном времени |

---

## 🏗️ Архитектура

```
┌──────────────────────────┐          ┌──────────────────────────────┐
│  КЛИЕНТ (любое устройство)│   WSS    │  СЕРВЕР (твой ПК)            │
│                          │◄────────►│                              │
│  myllm connect <url>     │  API Key │  myllm-server                │
│  → Чат                   │          │  → LLM модель (7B)           │
│  → Редактирование файлов │          │  → Движок инференса          │
│  → Git операции          │          │  → Доступ к файловой системе  │
│  → Выполнение команд     │          │  → Интеграция с Git          │
│                          │          │  → Умная память              │
└──────────────────────────┘          └──────────────────────────────┘
```

### Компоненты

| Компонент | Описание |
|-----------|-------------|
| `server/` | FastAPI сервер с REST API и WebSocket |
| `cli/` | CLI клиент для терминала |
| `src/model/` | Реализация Transformer модели |
| `src/tokenizer/` | BPE токенизатор |
| `src/training/` | Пайплайн тренировки модели |
| `src/inference/` | Движок инференса |
| `src/agent/` | AI агент с инструментами |
| `src/utils/` | Утилиты CLI |

---

## 🔧 Конфигурация

### Конфиг сервера

Расположение: `~/.myllm/server.json`

```json
{
  "api_keys": {
    "sk-abc123...": {"name": "ноутбук", "active": true}
  }
}
```

### Конфиг клиента

Расположение: `~/.myllm/client.json`

```json
{
  "server_url": "http://192.168.1.100:8000",
  "api_key": "sk-abc123..."
}
```

---

## 🛠️ Разработка

### Структура проекта

```
myllm/
├── server/                 # Реализация сервера
│   ├── app.py             # FastAPI приложение
│   ├── auth.py            # Управление API ключами
│   └── routes/            # API эндпоинты
│       ├── files.py       # Операции с файлами
│       ├── git.py         # Интеграция с Git
│       ├── exec.py        # Выполнение команд
│       └── ws.py          # WebSocket чат
├── cli/                   # CLI клиент
│   ├── client.py          # HTTP/WebSocket клиент
│   └── main.py            # CLI команды
├── src/                   # Ядро LLM
│   ├── model/             # Transformer модель
│   ├── tokenizer/         # BPE токенизатор
│   ├── training/          # Пайплайн тренировки
│   ├── inference/         # Движок инференса
│   └── agent/             # AI агент
├── install.sh             # Скрипт установки
├── requirements.txt       # Зависимости Python
└── setup.py               # Настройка пакета
```

### Запуск тестов

```bash
python3 run_tests.py
```

### Тренировка модели

```bash
python3 main.py --train data/training.txt --epochs 1
```

---

## 📜 Лицензия

MIT License — см. [LICENSE](LICENSE) для подробностей.

---

## 🤝 Участие в разработке

1. Форкни репозиторий
2. Создай ветку для фичи (`git checkout -b feature/amazing`)
3. Закоммитьи изменения (`git commit -m 'Добавил amazing фичу'`)
4. Запушь в ветку (`git push origin feature/amazing`)
5. Открой Pull Request

---

## 📧 Контакты

- GitHub: [@dima099990](https://github.com/dima099990)
- Репозиторий: [myllm](https://github.com/dima099990/myllm)

---

<p align="center">
  Сделано с ❤️ by <a href="https://github.com/dima099990">dima099990</a>
</p>
