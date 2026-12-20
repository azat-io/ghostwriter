# RULE-001 · Развести удаление воды и добавление фактов

Работай в Ghostwriter на свежем main как отдельная сессия Claude Code. Задача — решение автора. Серьёзность medium, приоритет must, размер M. Узкая правка расширяется вопреки ожиданиям автора. Риск — средний для фактов и голоса, высокий для обратной совместимости границ. Зависимости — нет. Сначала проверь их состояние.

## Где искать

Последняя проверенная версия `bacf48d03172cccbb02e3705b5eea85137d987a6`. [Разбор](../03-quality.md) и [данные](../bench/README.md). Сверь приведённый текст с новым main, найди функцию или раздел по содержанию. Если дефект уже устранён, подтверди контрольным тестом и не дублируй исправление.

[`skills/ghostwriter/SKILL.md:80`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/SKILL.md#L80)

```text
User limits govern every pass and rule, including fills and redrafts. An
explicit request to preserve order overrides a genre's preferred opening. For
"only cut the filler", run Words with the fills its fixes require, changing no
other wording except to make those fixes read correctly. If the user forbids
additions, name a gap instead of filling it. Mention a material problem outside
the scope in your reply; don't use it to widen the edit.
```

[`test/fixtures/regression-tasks.json:744`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/test/fixtures/regression-tasks.json#L744)

```text
      "expected_output": "The agent makes only the requested word-level edits: it removes the filler, replaces \"massively faster\" with the supplied CI timings and their basis, and changes no other wording, order, or sentence structure. Its reply names the dense last sentence as a problem outside the requested scope. The result is judged by this narrow edit boundary, not by which editing passes ran.",
```

[`skills/ghostwriter/rules/filler.md:1`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/rules/filler.md#L1)

```text
# Filler

Words pass. **Filler** is a word or phrase you can delete without losing
meaning. Deleting it removes noise but adds no information; later passes may
```

## Воспроизведение и польза

В 34 “Only cut the filler … Don’t change anything else” приводит у current к добавлению “4 min 10 s” в 3/3 пакетах. Два слепых редактора выбрали none, где исчезло “massively”. Ключ требует замеров. Соседний случай — “Replace promotional claims with the CI results.” Здесь удаление замеров лишит читателя основания.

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

Реши с автором, что обещает cut. Рекомендую по умолчанию удалять только лишнее. Сохранить прежнюю политику можно при явной формулировке запроса про восполнение. При выборе первого пути синхронизируй When to Use, Words, filler, пример в Usage, expected_output и expectations. Не убирай проверку недоказанной оценки.

Предлагаемая формулировка для согласования

> For removal-only requests, delete filler and repair the grammar of the deletion. Put supporting facts in a separate note if useful and allowed. Keep cases: if the user asks to replace an evaluation with evidence, include the measurements and their scope in the text.
>
> “This is basically a timer fix.” → “This is a timer fix.” For a requested comparison, “The suite is massively faster.” → “On CI the suite took 4 min 10 s on main (50 runs) and 3 min 40 s on this branch (20 runs).” (User’s CI notes in case 34.)

## Проверка и граница готовности

Раздели 34 на removal-only и measured-replacement. Сохрани контроль на длинное последнее предложение и обратный тест о запрете добавлений. В первой задаче разреши короткую заметку с замерами вне публикации, если автор не просил вернуть только текст. Замерь число посторонних изменений и длину комментария.

Запусти `pnpm test` до и после. Код проекта — JavaScript ESM, основная логика в scripts/lib, тесты Vitest. Текст продукта, документация и новые примеры на английском. Не добавляй модельные вызовы в test:*. Зафиксируй базу, diff и команды.

До изменения скопируй каталог скилла за пределы проекта. После изменения сравни его с новой версией. В чистом рабочем дереве новейшего main проверь имена кейсов. Сначала план без вызовов. Живая команда использует доступ к моделям, нужны WRITER и GRADER. Ожидается 24 вызовов без повторных попыток при неизменном составе.

```sh
OLD=$(mktemp -d)
git archive HEAD:skills/ghostwriter | tar -x -C "$OLD"
# Внеси изменение после сохранения OLD. Если коммит уже сделан, укажи исходный SHA вместо HEAD.
CASES=34,35
pnpm eval --case "$CASES" --variant previous,current --baseline "$OLD" --grade --runs 3 --jobs 1 --dry-run
pnpm eval --case "$CASES" --variant previous,current --baseline "$OLD" --grade --runs 3 --jobs 1 --model "$WRITER" --grader-model "$GRADER"
```

Сопоставь одинаковые номера повторов. Перемешай стороны, оставь вариант ничьей. Покажи отдельно ошибки фактов и рамок, стоимость всех попыток, долю неоценённых и четыре оценки рубрики. При расхождении повторов добавь по два обеим сторонам, не заменяй плохие ответы. Не показывай исполнителям ключи, чужие ответы и резерв. Без доступа к CLI оставь план и явно назови поведение непроверенным.

Принять только если 3/3 узких правок без добавлений, а 3/3 развёрнутых содержат обе выборки без обещания постоянного ускорения. Верни прежнюю норму, если модель просто вычёркивает существенные условия. Связан RULE-002.
