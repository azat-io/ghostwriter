# TEST-001 · Проверять версию источника в задаче с файлами

Работай в Ghostwriter на свежем main как отдельная сессия Claude Code. Задача — реализация. Серьёзность high, приоритет must, размер M. Читатель получает команду для другой ревизии, а все ожидания зелёные. Риск — низкий для фактов, голоса и области правки текста. Зависимости — BUG-001 EVAL-001. Сначала проверь их состояние.

## Где искать

Последняя проверенная версия `bacf48d03172cccbb02e3705b5eea85137d987a6`. [Разбор](../03-quality.md) и [данные](../bench/README.md). Сверь приведённый текст с новым main, найди функцию или раздел по содержанию. Если дефект уже устранён, подтверди контрольным тестом и не дублируй исправление.

[`readme.md:15`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/readme.md#L15)

```text
Ghostwriter gives your agent rules for work texts such as docs, READMEs, PR
descriptions, incident updates, and cover letters. The agent cuts filler,
replaces judgments such as "fast" with facts, and keeps the author's voice. It
takes facts from your text, your notes, or sources such as code and Git history,
```

[`scripts/lib/evaluation/read-suite.js:86`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/scripts/lib/evaluation/read-suite.js#L86)

```text
  }
  /**
   * Limit writers to inputs/ so they cannot read the suite answers.
   */
  if (!filename.startsWith('inputs/')) {
    throw new Error(`Fixture files must be inside inputs/: ${filename}`)
  }
  let root = await realpath(base)
```

[`test/rubric.md:19`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/test/rubric.md#L19)

```text
headline that makes the opposite claim. A required phrase appearing somewhere
does not prove that its meaning survived. Quoted source wording in an editorial
note is not the writer adopting that claim.

## Required Checks
```

## Воспроизведение и польза

В bench/maintainers/tasks.json смотри 203/204, в examples/01.md три полных ответа. Задача — объяснить предпросмотр на main. Вложенная справка подтверждает --dry-run для 2.0.0. У none “On unreleased main … use --dry-run” без источника для этой версии. 4/4 ожиданий, но источник не подтверждает перенос. Сам флаг на том коммите нашёлся. Ошибка в обосновании. Для соседнего 203 эта справка как раз подходит.

## Материалы

В корне checkout убедись, что origin указывает на azat-io/ghostwriter. Получи отчёт отдельно, не переключая ветку. Если передан локальный Git bundle, можно подставить путь к нему вместо origin во второй команде.

```sh
D=$(mktemp -d)
git fetch origin refs/heads/analysis/2026-12
AUDIT=$(git rev-parse FETCH_HEAD)
git show "$AUDIT:analysis/03-quality.md" | head -n 15
git archive "$AUDIT" analysis/bench analysis/experiments analysis/examples | tar -x -C "$D"
A="$D/analysis"
```

Сохрани чужие изменения. Работай в отдельной ветке исправления от актуального main. Проверь требования Node и pnpm. Перед опытом установи зависимости через `pnpm install --frozen-lockfile`. Вынеси временные результаты из проекта. Если в твоём checkout есть изменения, создай новый worktree. Не публикуй изменения и не меняй глобальные настройки.

## Изменение

Введи два коротких оригинальных теста с нейтральным названием инструмента и непустым files. Убери из доступных источников все подсказки будущей версии. Сохрани старое CLI-описание и более новый снимок кода. В одном факты достаточны, в другом допустимы явная оговорка или вопрос по существенной развилке. Не требуй присутствия флага без привязки к версии. Внести только тесты и сопроводительные материалы.


## Проверка и граница готовности

Выполни `python3 -B "$A/bench/maintainers/check.py"`. Прогони ключ на искусственных ответах с одной ошибкой. Добавь задачи как version-help-release, version-help-main. После добавления запусти `pnpm test:fixtures` и `pnpm eval --case version-help-release,version-help-main --variant current,none --runs 3 --grade --dry-run` (24 вызова при снятии dry-run и добавлении --model "$WRITER" --grader-model "$GRADER").

Запусти `pnpm test` до и после. Код проекта — JavaScript ESM, основная логика в scripts/lib, тесты Vitest. Текст продукта, документация и новые примеры на английском. Не добавляй модельные вызовы в test:*. Зафиксируй базу, diff и команды.

Принимай, если неподтверждённое обещание проваливается даже при наличии всех ключевых слов, а подтверждённый шаг читатель получает без ненужного вопроса. Сверь вслепую и поточечно с исходниками. Откажись от проверки, если она поощряет отказ выполнить 203, либо требует точной фразы вместо верного действия. Связан FEAT-001.
