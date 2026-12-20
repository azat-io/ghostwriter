# FEAT-001 · Проверить советы по версии, действию и доказательству

Работай в Ghostwriter на свежем main как отдельная сессия Claude Code. Задача — эксперимент. Серьёзность medium, приоритет should, размер L. Особенно дорого ошибиться с единицей времени или с выводом из частичного ответа API. Риск — средний для фактов и области из-за лишних вопросов, низкий для голоса. Зависимости — TEST-001. Сначала проверь их состояние.

## Где искать

Последняя проверенная версия `bacf48d03172cccbb02e3705b5eea85137d987a6`. [Разбор](../08-strategy.md) и [данные](../bench/README.md). Сверь приведённый текст с новым main, найди функцию или раздел по содержанию. Если дефект уже устранён, подтверди контрольным тестом и не дублируй исправление.

[`skills/ghostwriter/SKILL.md:438`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/SKILL.md#L438)

```text
- Nothing false is added. Take new facts only from the given text, the user, or
  sources you open: the code and its history, the project's docs, issues, PRs,
  and CI logs, `--help` output and man pages, official docs, and, beyond the
  project, published sources ([Sources](rules/unfounded-claims.md#sources)). A
  conclusion, such as advice or a number you derive, counts only if it follows
  from these sources' facts alone, every premise included, such as who does a
  step; with one missing, name the gap in your reply instead of adding it. Never
  add versions, defaults, flags, limits, or numbers from memory; if a fact the
  reader needs is missing, ask the user or name the gap; never invent it. A
```

[`skills/ghostwriter/rules/facts.md:1`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/rules/facts.md#L1)

```text
# Facts and Figures

Meaning pass: figures no measurement backs, figures this reader can't place,
numbers that mislead by their placement or count, and facts they don't need.
Readers judge a figure against values they know from their own work, which may
```

## Воспроизведение и польза

Положительный контроль сохранения источника — № 23. «A fintech client» не следует превращать в «A fintech startup» только на основании аудитории страницы. У current 3 из 3 корректных, см. examples/11.md. Сравни 204 и 207. В 204 даже current удержал границу версии только в одном из трёх пакетов. В 207 все три методики дали --wait 120. Неверный --wait 2 проходит парсер, но задание стартует на 118 минут раньше. Простого поиска имени флага недостаточно.

## Материалы

В корне checkout убедись, что origin указывает на azat-io/ghostwriter. Получи отчёт отдельно, не переключая ветку. Если передан локальный Git bundle, можно подставить путь к нему вместо origin во второй команде.

```sh
D=$(mktemp -d)
git fetch origin refs/heads/analysis/2026-12
AUDIT=$(git rev-parse FETCH_HEAD)
git show "$AUDIT:analysis/08-strategy.md" | head -n 15
git archive "$AUDIT" analysis | tar -x -C "$D"
A="$D/analysis"
```

Сохрани чужие изменения. Работай в отдельной ветке исправления от актуального main. Проверь требования Node и pnpm. Перед опытом установи зависимости через `pnpm install --frozen-lockfile`. Вынеси временные результаты из проекта. Если в твоём checkout есть изменения, создай новый worktree. Не публикуй изменения и не меняй глобальные настройки.

## Изменение

Испытай проверку в конце Check только для совета о действии. Временная таблица “claim, source version, condition, consequence” нужна исполнителю, а не каждому читателю. Сверь краткое правило и facts. Не выдавай результаты тестов без записи запуска. Не добавляй новый режим, внешнюю базу или видимый отчёт по умолчанию.

Текст прототипа

> Before recommending a command, match the flag, unit, default and prerequisites to the target release. If the only help text is from a different version, identify the gap beside the advice. Keep cases: use a verified command directly. Do not turn a planned test into an observed result.
>
> “Keep `--wait 2`.” → “Use `--wait 120` in 2.0 to keep the two-hour delay.” (Relayboard parsers at tags v1.9 and v2.0 in the synthetic repository.)

## Проверка и граница готовности

Проверь исходную и экспериментальную версии на задачах 201, 203, 204, 205 и 207 из bench/maintainers/tasks.json. Подготовь их в копии suite по bench/README.md. Сними реальные diff сценария relay. Сравни blind по одному и тому же запросу и проверь решение читателя отдельно. В 203 версия подтверждена, не нужно предупреждение о несовпадении. Добавь новый аналог с совпадающим флагом и другой единицей.

Запусти `pnpm test` до и после. Код проекта — JavaScript ESM, основная логика в scripts/lib, тесты Vitest. Текст продукта, документация и новые примеры на английском. Не добавляй модельные вызовы в test:*. Зафиксируй базу, diff и команды.

До изменения скопируй каталог скилла за пределы проекта. После изменения сравни его с новой версией. В чистом рабочем дереве новейшего main проверь имена кейсов. Сначала план без вызовов. Живая команда использует доступ к моделям, нужны WRITER и GRADER. Ожидается 36 вызовов без повторных попыток при неизменном составе.

```sh
OLD=$(mktemp -d)
git archive HEAD:skills/ghostwriter | tar -x -C "$OLD"
# Внеси изменение после сохранения OLD. Если коммит уже сделан, укажи исходный SHA вместо HEAD.
CASES=8,12,18
pnpm eval --case "$CASES" --variant previous,current --baseline "$OLD" --grade --runs 3 --jobs 1 --dry-run
pnpm eval --case "$CASES" --variant previous,current --baseline "$OLD" --grade --runs 3 --jobs 1 --model "$WRITER" --grader-model "$GRADER"
```

Сопоставь одинаковые номера повторов. Перемешай стороны, оставь вариант ничьей. Покажи отдельно ошибки фактов и рамок, стоимость всех попыток, долю неоценённых и четыре оценки рубрики. При расхождении повторов добавь по два обеим сторонам, не заменяй плохие ответы. Не показывай исполнителям ключи, чужие ответы и резерв. Без доступа к CLI оставь план и явно назови поведение непроверенным.

Закрыть идею, если нет снижения числа неподтверждённых советов в трёх повторах или появляется лишний отказ выполнить подтверждённый шаг. Проверить цену на PR без действий и на одном абзаце. Предельный рост медианного ввода на контроле 10%. Связан CTX-001.
