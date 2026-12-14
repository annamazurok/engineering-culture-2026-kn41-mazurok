# Пайплайн

## Дефект 1. CI не запускався на pull request

Що було не так. У `ci.yml` у розділі `on:` був лише `push` у `main`, тому на pull request жоден job пайплайна не стартував, а значить, і перевірки lint та test нічого не гальмували.

Як побачила. У PR №18 серед перевірок були тільки «Перевірка курсу» і «Мутанти курсу», а `CI / lint`, `CI / test`, `CI / build` не було зовсім. Через це на кроці 7 у списку required checks нічого було б вибрати.

Як полагодила. Додала `pull_request:` у розділ `on:`. Коміт: (https://github.com/annamazurok/engineering-culture-2026-kn41-mazurok/pull/18/changes/b1f4aa5e2972e1bd6361ec9495f4562d50eb5423).

## Дефект 2. У job lint не було checkout

Що було не так. Job `lint` починався одразу з `setup-python`, без `actions/checkout`. На чистій машині ранера немає коду репозиторію, тож `make lint` не мав чого перевіряти.

Як побачила. Знайшла читанням файлу, порівнявши кроки job lint з test і build, у яких checkout був.>

Як полагодила. Додала першим кроком `actions/checkout@v7` у job `lint`. Коміт: (https://github.com/annamazurok/engineering-culture-2026-kn41-mazurok/pull/18/changes/b1f4aa5e2972e1bd6361ec9495f4562d50eb5423).

## Дефект 3. continue-on-error у кроці тестів

Що було не так. У кроці «Тести» job `test` стояв `continue-on-error: true`. Крок міг упасти, а job усе одно вважався успішним, тож червоні тести давали зелений результат.

Як побачила. Навмисно змінила очікуване число в `test_single_item_with_quantity_one` зі 100 на 101 і запушила. Після виправлення: job `test` почервонів на кроці «Тести», у логах було `assert 100 == 101`. `build` і «Мутанти курсу» теж почервоніли, `lint` лишився зеленим. Потім повернула тест, і все знову зелене.

Як полагодила. Видалила рядок `continue-on-error: true`. Коміт: (https://github.com/annamazurok/engineering-culture-2026-kn41-mazurok/pull/18/changes/b1f4aa5e2972e1bd6361ec9495f4562d50eb5423).