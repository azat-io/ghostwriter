# DOCS-002 · Отделить обещания навыка от измерений

Работай в Ghostwriter на свежем main как отдельная сессия Claude Code. Задача — реализация. Серьёзность medium, приоритет should, размер S. Мейнтейнеру важно понимать, что проверять перед публикацией. Риск — низкий для фактов, голоса и области правки текста. Зависимости — нет. Сначала проверь их состояние.

## Где искать

Последняя проверенная версия `bacf48d03172cccbb02e3705b5eea85137d987a6`. [Разбор](../06-ux.md) и [данные](../bench/README.md). Сверь приведённый текст с новым main, найди функцию или раздел по содержанию. Если дефект уже устранён, подтверди контрольным тестом и не дублируй исправление.

[`readme.md:15`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/readme.md#L15)

```text
Ghostwriter gives your agent rules for work texts such as docs, READMEs, PR
descriptions, incident updates, and cover letters. The agent cuts filler,
replaces judgments such as "fast" with facts, and keeps the author's voice. It
takes facts from your text, your notes, or sources such as code and Git history,
and names what's missing instead of inventing it.
```

[`readme.md:38`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/readme.md#L38)

```text
The output is from one run in Claude Code with Claude Opus 5.5.

## Limits

- The rules and examples are in English. Regression tasks cover only English
  text.
- It won't make claims bigger than their facts. With few facts to work from, it
  may shorten the draft and list what's missing.
- Context use is large. A full writing, editing, or review task loads `SKILL.md`
  and ten core rule files, more than 17,000 words, before any genre rules, even
```

[`readme.md:115`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/readme.md#L115)

```text
problems need, even for a single paragraph. An edit limited to a kind of change,
such as removing filler, loads the rules for its relevant passes.

## What It Won't Do

- Invent facts, numbers, quotes, clients, results, or experience; made-up
```

## Воспроизведение и польза

В 209 none написал “There’s no measure of how reliably it checks code or Git history.” Аудит установил лишь отсутствие файлов у 40 штатных заданий. В опыте на реальном локальном Git три варианта успешно заменили --wait 2 на --wait 120. Нельзя из одного репозитория вывести переносимость. В 210–212 один замер и отсутствие замера различаются.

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

Оставь README коротким. Смени абсолютную гарантию на описание инструкции. Добавь запрос с именованной версией и границей измерения. При изменении состава fixtures проверь число заново и не встраивай устаревающую статистику.

Вариант текста

> Ghostwriter asks the agent to check claims against the sources you allow. Name the release you are documenting and give the agent its files or Git history. Verify version-specific commands before publishing.
>
> “Draft upgrade notes for v2.0 from the tagged parser and tests. Separate tests added from tests run.”

## Проверка и граница готовности

Сверь с bench/maintainers/inputs/ghost-audit.txt, bench/data/git-current.json и фактическими полями files новой версии. Проверь пример на 210–212 вручную, особенно единственный запуск на ноутбуке с 74 секундами и двумя облаками. Чтение английского README оценить отдельно от исправности CLI.

Запусти `pnpm test` до и после. Код проекта — JavaScript ESM, основная логика в scripts/lib, тесты Vitest. Текст продукта, документация и новые примеры на английском. Не добавляй модельные вызовы в test:*. Зафиксируй базу, diff и команды.

Готово, если новичок может назвать источник, версию, границы одного замера и необходимость ручной проверки. Не обещать превосходство на всех задачах. Если нужен длинный отчёт, дай ссылку вместо переноса таблицы. Связан TEST-001.
