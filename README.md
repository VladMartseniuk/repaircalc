# RepairCalc — підсистема розрахунку кількості матеріалів для ремонту

Python + FastAPI + SQLite. Програмна реалізація до лабораторної роботи № 5
(дисципліна «Розробка систем комп'ютерного проектування», КНІТ-12).

Підсистема за описом кімнати й обраних матеріалів (плитка, фарба, шпалери, ламінат)
повертає кількість у одиницях закупівлі, вартість і пояснення формул.

## Що потрібно встановити (Windows)

| Програма | Навіщо | Де взяти |
|---|---|---|
| Python 3.12 або новіший | запуск програми й тестів | https://www.python.org/downloads/ (на першому екрані встановлення поставте галочку **Add python.exe to PATH**) |
| Visual Studio Code | редактор (у вас уже є) | https://code.visualstudio.com |
| Розширення VS Code «Python» (Microsoft) | запуск, налагодження, тести | вкладка Extensions (Ctrl+Shift+X) |
| Git | контроль версій | https://git-scm.com/downloads |
| SQLite | **окремо встановлювати не потрібно**: модуль `sqlite3` входить до Python | — |
| (необов'язково) розширення «SQLite Viewer» у VS Code | подивитися вміст файлу `repaircalc.db` | вкладка Extensions |

Перевірка після встановлення (термінал VS Code: **Ctrl+`**):

```powershell
python --version
git --version
```

## Перший запуск

1. Розпакуйте архів, у VS Code виберіть **File → Open Folder** і відкрийте каталог `repaircalc`.
2. Відкрийте термінал (**Ctrl+`**) і створіть віртуальне середовище:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   Якщо PowerShell забороняє виконання скриптів, один раз виконайте
   `Set-ExecutionPolicy -Scope Process Bypass` і повторіть активацію.
   (У cmd: `.venv\Scripts\activate.bat`; у macOS/Linux: `source .venv/bin/activate`.)
3. Встановіть залежності:

   ```powershell
   pip install -r requirements-dev.txt
   ```
4. VS Code може запитати інтерпретатор: натисніть **Ctrl+Shift+P → Python: Select Interpreter** і
   виберіть `.venv`.

## Запуск тестів і покриття

```powershell
python -m pytest                      # усі тести
python -m pytest -v                   # з назвами тестів
python -m pytest --cov=repaircalc --cov-branch --cov-report=term-missing
python -m pytest --cov=repaircalc --cov-branch --cov-report=html   # звіт у htmlcov/index.html
```

Очікуваний результат: `113 passed`, покриття 100 % операторів і розгалужень.

## Запуск сервера й вебінтерфейсу

```powershell
python -m uvicorn repaircalc.main:app --reload
```

- вебформа: http://127.0.0.1:8000
- документація API (Swagger UI, створюється автоматично): http://127.0.0.1:8000/docs
- файл бази даних `repaircalc.db` створюється в поточному каталозі під час першого запуску;
  шлях можна змінити змінною середовища `REPAIRCALC_DB`
  (PowerShell: `$env:REPAIRCALC_DB="D:\data\repair.db"`).

Зупинка сервера — **Ctrl+C** у терміналі. Щоб почати з порожньої бази, видаліть файл `repaircalc.db`.

## Приклад запиту (контрольний приклад ЛР2)

```powershell
curl.exe -X POST http://127.0.0.1:8000/api/calculate -H "Content-Type: application/json" -d "@example_request.json"
```

Файл `example_request.json` лежить у корені проєкту. Очікується: 144 плитки (14 коробок), 7,469 л фарби
(3 банки), 25 смуг шпалер (9 рулонів), 12,84 м² ламінату (6 упаковок), разом 2 552 000 коп. (25 520,00 грн).

## Git

```powershell
git init
git add .
git commit -m "RepairCalc: підсистема розрахунку матеріалів"
```

Щоб опублікувати код: створіть порожній репозиторій на GitHub і виконайте
`git remote add origin <адреса>` та `git push -u origin main` (перед цим `git branch -M main`).

## Структура

```
repaircalc/
├── repaircalc/
│   ├── core/        підсистема розрахунку (чисті функції, без бази й API)
│   ├── api/         маршрути, моделі Pydantic, обробка помилок
│   ├── db/          схема SQLite, підключення, репозиторій
│   ├── static/      вебформа (index.html)
│   └── main.py      створення застосунку
├── tests/           автоматичні тести pytest
├── requirements.txt, requirements-dev.txt, pytest.ini
└── example_request.json
```

## Типові проблеми

- **`python` не знайдено** — перевстановіть Python із галочкою *Add python.exe to PATH* або запускайте `py -m ...`.
- **Порт 8000 зайнятий** — додайте `--port 8001`.
- **`ModuleNotFoundError: fastapi`** — не активовано `.venv` або не виконано `pip install -r requirements-dev.txt`.
- **Помилка 404 на `/`** — запускайте команду з каталогу `repaircalc` (де лежить пакет `repaircalc`).

## Додавання матеріалів

Відкрийте вкладку «Довідник матеріалів» на сторінці http://127.0.0.1:8000, у блоці «Додати матеріал» виберіть тип, введіть назву, ціну в гривнях (можна не вказувати) і характеристики, натисніть «Додати до довідника». Новий матеріал одразу з'явиться у списку на вкладці «Розрахунок». Те саме можна зробити через `POST /api/materials` у документації http://127.0.0.1:8000/docs.
