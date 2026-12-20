# DOCS-001 · Диагностировать установку из корня проекта

Работай в Ghostwriter на свежем main как отдельная сессия Claude Code. Задача — реализация. Серьёзность medium, приоритет should, размер S. Пользователь получает успешный код проверки при изменённой локальной версии. Риск — низкий для фактов, голоса и области правки текста. Зависимости — нет. Сначала проверь их состояние.

## Где искать

Последняя проверенная версия `bacf48d03172cccbb02e3705b5eea85137d987a6`. [Разбор](../06-ux.md) и [данные](../bench/README.md). Сверь приведённый текст с новым main, найди функцию или раздел по содержанию. Если дефект уже устранён, подтверди контрольным тестом и не дублируй исправление.

[`readme.md:53`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/readme.md#L53)

```text

```sh
npx skills add azat-io/ghostwriter --skill ghostwriter
```

[Skills](https://github.com/vercel-labs/skills) installs it for the agents you
```

[`readme.md:70`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/readme.md#L70)

```text
Use `npx skills check` to check installed skills for updates and
`npx skills update` to install them.
```

## Воспроизведение и польза

С установленным skills 1.11.0 из packages/worker/src команда list сообщает “No project skills found”, а Codex видит карточку. Изменённый goal.md даёт check exit 1 из корня и 0 из подкаталога. Это поведение внешнего установщика. Не исправляй его в этом репозитории.

## Материалы

В корне checkout убедись, что origin указывает на azat-io/ghostwriter. Получи отчёт отдельно, не переключая ветку. Если передан локальный Git bundle, можно подставить путь к нему вместо origin во второй команде.

```sh
D=$(mktemp -d)
git fetch origin refs/heads/analysis/2026-12
AUDIT=$(git rev-parse FETCH_HEAD)
git show "$AUDIT:analysis/06-ux.md" | head -n 15
git archive "$AUDIT" analysis/bench analysis/experiments analysis/examples | tar -x -C "$D"
A="$D/analysis"
```

Сохрани чужие изменения. Работай в отдельной ветке исправления от актуального main. Проверь требования Node и pnpm. Перед опытом установи зависимости через `pnpm install --frozen-lockfile`. Вынеси временные результаты из проекта. Если в твоём checkout есть изменения, создай новый worktree. Не публикуй изменения и не меняй глобальные настройки.

## Изменение

Добавь короткое примечание к Installation. Укажи путь и команду проверки версии, обновление и проверенный способ восстановить проектную копию. Для пользователя с ручной установкой не предполагай наличие lock. Не предлагай перезапись локальных правок.

Предлагаемый текст

> Run `npx skills list` and `npx skills check` from the project directory that contains `skills-lock.json`. Check for local changes before updating. With skills 1.11.0, running the check from a subdirectory can miss the project installation.

## Проверка и граница готовности

Прочитай bench/ux/install.py и install.json. Повтори в одноразовом проекте с отдельным HOME, без ключей. Сравни чистую и изменённую копии, корень и подкаталог, list, check, update, remove. Запиши версию CLI и различия от 1.11.0. Модельные вызовы не нужны, сверка карточки не доказывает применение.

Запусти `pnpm test` до и после. Код проекта — JavaScript ESM, основная логика в scripts/lib, тесты Vitest. Текст продукта, документация и новые примеры на английском. Не добавляй модельные вызовы в test:*. Зафиксируй базу, diff и команды.

Проверяющему достаточно первого экрана инструкции, чтобы заметить локальную правку и не затереть её. При несовпадении актуального установщика укажи границу версий. Откати совет, если он затрагивает глобальный профиль.
