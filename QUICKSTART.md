# MyLLM - Quick Start

## Установка

```bash
# Клонировать проект
cd /opt/myllm

# Установить зависимости
pip install -r requirements.txt
```

## Использование

### CLI режим
```bash
python3 main.py
```

### Тренировка модели
```bash
python3 main.py --train data/sample_training.py --epochs 1
```

### Web UI
```bash
python3 web_ui.py
# Открыть http://localhost:8000
```

### Запуск тестов
```bash
python3 run_tests.py
```

## Структура проекта

```
myllm/
├── src/
│   ├── model/          # Transformer модель
│   ├── tokenizer/      # BPE токенизатор
│   ├── training/       # Тренер
│   ├── inference/      # Движок инференса
│   ├── agent/          # Агентный слой
│   └── utils/          # Утилиты
├── data/               # Данные для тренировки
├── tests/              # Тесты
├── config.json         # Конфигурация
├── main.py             # Точка входа
├── web_ui.py           # Web интерфейс
└── requirements.txt    # Зависимости
```

## Команды CLI

- `/help` - Показать справку
- `/clear` - Очистить историю
- `/files` - Просмотр файлов
- `/git` - Git операции
- `/memory` - Просмотр памяти
- `/exit` - Выход

## Примеры использования

```
> Прочитай файл main.py
> Создай функцию для сортировки массива
> Исправь баг в utils.py
> Закоммити изменения с сообщением "fix: resolve import error"
> Найди в интернете best practices для Python async
```

## Архитектура

- **Transformer** (7B) - ядро модели
- **BPE Tokenizer** - токенизация
- **ReAct Agent** - цикл рассуждений
- **Smart Notes** - память между сессиями
- **Context Windowing** - контекстные окна как Claude Code
