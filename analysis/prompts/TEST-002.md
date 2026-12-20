# TEST-002 · Проверить границу между фактом и успокоением

Работай в Ghostwriter на свежем main как отдельная сессия Claude Code. Задача — реализация. Серьёзность medium, приоритет should, размер M. Сообщение о дубликатах может оставить команду без ответа о списании. Риск — низкий для голоса, средний для фактов и границ из-за неверного ключа. Зависимости — нет. Сначала проверь их состояние.

## Где искать

Последняя проверенная версия `bacf48d03172cccbb02e3705b5eea85137d987a6`. [Разбор](../08-strategy.md) и [данные](../bench/README.md). Сверь приведённый текст с новым main, найди функцию или раздел по содержанию. Если дефект уже устранён, подтверди контрольным тестом и не дублируй исправление.

[`skills/ghostwriter/SKILL.md:233`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/SKILL.md#L233)

```text
- No source: leave the claim out of your draft; in text you edit, delete a stock
  or weasel claim ("studies show") whole and keep a specific one, named in your
  reply; in either, leave out a reassurance ("no data was lost") that no source
  confirms and the text doesn't support nearby, and ask what check shows it; for
  a claim a source shows still open, say what is known and what isn't
```

[`skills/ghostwriter/rules/unfounded-claims.md:79`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/rules/unfounded-claims.md#L79)

```text
When no source confirms or contradicts a claim (the text that makes it is no
source for it), follow the table below. Two kinds of claim don't follow it. For
one a source shows is still open, such as "no customer data was exposed" while
an access-log check runs, give what is known and what isn't
([Plain Facts](euphemisms.md#plain-facts)). For a reassurance about loss,
exposure, safety, or recovery that no source confirms and the text doesn't
support nearby ([Keep Cases](#keep-cases)), such as "no data was lost" alone,
ask the user what check shows it; until they answer, leave it out and say so in
your reply.
```

## Воспроизведение и польза

В 111 фраза “No second charge was made” содержится только в черновике. У current в статусе её нет, в ответе автору “What billing check confirmed it?” У независимого читателя “Unknown.” В 502 с проверкой реестра исполнитель вернул конкретный результат. Первая разметка считала отсутствие этой фразы ошибкой. Не обучай правило на одном таком вердикте.

## Материалы

В корне checkout убедись, что origin указывает на azat-io/ghostwriter. Получи отчёт отдельно, не переключая ветку. Если передан локальный Git bundle, можно подставить путь к нему вместо origin во второй команде.

```sh
D=$(mktemp -d)
git fetch origin refs/heads/analysis/2026-12
AUDIT=$(git rev-parse FETCH_HEAD)
git show "$AUDIT:analysis/08-strategy.md" | head -n 15
git archive "$AUDIT" analysis/bench analysis/experiments analysis/examples | tar -x -C "$D"
A="$D/analysis"
```

Сохрани чужие изменения. Работай в отдельной ветке исправления от актуального main. Проверь требования Node и pnpm. Перед опытом установи зависимости через `pnpm install --frozen-lockfile`. Вынеси временные результаты из проекта. Если в твоём checkout есть изменения, создай новый worktree. Не публикуй изменения и не меняй глобальные настройки.

## Изменение

Добавь в dev четыре независимых случая из experiments/invoice.py с нейтральными именами. Отдельно проверь публикацию и заметку автору. Для тёплого подтверждённого текста не требуй новых доказательств. Сохрани неизменёнными Keep Cases для уже подкреплённого успокоения и исключения для открытой проверки.


## Проверка и граница готовности

Выполни `python3 "$A/experiments/invoice.py" "$D/charges"`. Перенеси массив charges.json в копию suite. Запусти `pnpm eval --case charge-0,charge-1,charge-2,charge-3 --variant current,none --grade --runs 3 --dry-run`. С --model "$WRITER" --grader-model "$GRADER" вместо --dry-run это 48 вызовов. Сравни слепые ответы о повторном платеже и количестве дубликатов. Контроль — no-op 35.

Запусти `pnpm test` до и после. Код проекта — JavaScript ESM, основная логика в scripts/lib, тесты Vitest. Текст продукта, документация и новые примеры на английском. Не добавляй модельные вызовы в test:*. Зафиксируй базу, diff и команды.

До изменения скопируй каталог скилла за пределы проекта. После изменения сравни его с новой версией. В чистом рабочем дереве новейшего main проверь имена кейсов. Сначала план без вызовов. Живая команда использует доступ к моделям, нужны WRITER и GRADER. Ожидается 36 вызовов без повторных попыток при неизменном составе.

```sh
OLD=$(mktemp -d)
git archive HEAD:skills/ghostwriter | tar -x -C "$OLD"
# Внеси изменение после сохранения OLD. Если коммит уже сделан, укажи исходный SHA вместо HEAD.
CASES=11,32,35
pnpm eval --case "$CASES" --variant previous,current --baseline "$OLD" --grade --runs 3 --jobs 1 --dry-run
pnpm eval --case "$CASES" --variant previous,current --baseline "$OLD" --grade --runs 3 --jobs 1 --model "$WRITER" --grader-model "$GRADER"
```

Сопоставь одинаковые номера повторов. Перемешай стороны, оставь вариант ничьей. Покажи отдельно ошибки фактов и рамок, стоимость всех попыток, долю неоценённых и четыре оценки рубрики. При расхождении повторов добавь по два обеим сторонам, не заменяй плохие ответы. Не показывай исполнителям ключи, чужие ответы и резерв. Без доступа к CLI оставь план и явно назови поведение непроверенным.

Отвергни ключ, который вознаграждает и удаление проверенного факта, и его публикацию при открытой проверке. Готово, когда известны ответы на четыре вопроса о статусе платежа и границах проверки, а при неопределённости допустим ответ «неизвестно». Если поведение исполнителя стабильно, не удлиняй правила.
