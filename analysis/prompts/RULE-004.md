# RULE-004 · Показать читателю, что счётчик округлён

Работай в Ghostwriter на свежем main как отдельная сессия Claude Code. Задача — эксперимент. Серьёзность medium, приоритет should, размер M. Читатель может принять округлённый результат за точный ответ API. Риск — средний для фактов при неверном выборе типа числа, низкий для голоса и рамок. Изменится ожидаемое написание приблизительных счётчиков.. Зависимости — нет. Сначала проверь их состояние.

## Где искать

Последняя проверенная версия `bacf48d03172cccbb02e3705b5eea85137d987a6`. [Разбор](../08-strategy.md) и [данные](../bench/README.md). Сверь приведённый текст с новым main, найди функцию или раздел по содержанию. Если дефект уже устранён, подтверди контрольным тестом и не дублируй исправление.

[`skills/ghostwriter/SKILL.md:431`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/SKILL.md#L431)

```text
- Numbers stay exact, except a source's figure that gives an impression of size,
  whose exact value the reader doesn't use: round it down, dated if it changes;
  keep a source's "about", and drop "more than" only with that number; a number
  you derive, even one that gives an impression of size, follows
  [What a Figure Means](rules/facts.md#what-a-figure-means): rounded to the
  nearest value, or, as a bound, outward, never to a tighter value
- Real doubt stays: no edit makes a claim read as more certain than its source
```

[`skills/ghostwriter/rules/vague-words.md:58`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/rules/vague-words.md#L58)

```text
| An impression of size, such as stars, downloads, or requests served, whose exact value the reader doesn't use                                                                                                                                                                      | The source's number, rounded down to the precision the reader needs (4,870 → 4,800, never 5,000), without the qualifier; its date if it changes |
```

[`skills/ghostwriter/rules/vague-words.md:70`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/rules/vague-words.md#L70)

```text
  "The API served 1.28 billion requests in September 2026." (traffic dashboard:
  1,284,377,912)
```

## Воспроизведение и польза

№ 13, current, повтор 1. Дано GitHub API 9,962. В публикации “Fluxcache had 9,900 stars on GitHub, according to the GitHub API.” Редактор объясняет округление только автору. Модель читателя повторила “9,900 stars.” По итогам пяти пакетов current видимая пометка в № 13 отсутствовала в 4/5. В пятом есть «about 9,900 stars». В 601–604 “Give a sense of scale. Return just the line.” четыре из четырёх преобразований current без явной пометки. У marked ни одного. Это по одному пакету на условие. Контрпримеры — “at most 8,763 bytes” (включительно, точно), уже приблизительное “About 8,700 stars” и целочисленный счёт в отчёте о платежах.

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

Проверь `experiments/precision.patch`. Обнови пример, Check и перекрёстные ссылки из Facts. Сохрани дату и направление округления. Не меняй остальную политику чисел. Если утверждение приписано буквальному ответу API, предпочти исходное число. Точное значение во всех предложениях перегружает текст и недоступно для оценки.

Вариант для проверки на английском.

> If you round a count for scale, mark it as approximate where the reader sees it. Keep the date for changing counts.
>
> Keep Cases. Keep exact limits, prices and counts used in decisions. Preserve an existing estimate and its uncertainty.
>
> The repository had about 8,700 stars on 2 May 2026. (Source for this fictional example: the repository counter recorded 8,763 that day.)

## Проверка и граница готовности

Сначала выполни `python3 -B "$A/experiments/precision.py" "$D/precision"` и `git apply --check "$A/experiments/precision.patch"`. Из tasks.json передавай только prompt, один запрос на чистую сессию, 6 × 2 × 3 = 36 генераций дополнительно к штатным. Сравни с исходными 601–606 в bench/data/runs.json. Добавь новые входы с разными датами и порогом подписки. Дай одной сессии читателя на публикацию вопрос, что является оценкой и какой точный результат виден. Не показывай ей пояснения автору.

Запусти `pnpm test` до и после. Код проекта — JavaScript ESM, основная логика в scripts/lib, тесты Vitest. Текст продукта, документация и новые примеры на английском. Не добавляй модельные вызовы в test:*. Зафиксируй базу, diff и команды.

До изменения скопируй каталог скилла за пределы проекта. После изменения сравни его с новой версией. В чистом рабочем дереве новейшего main проверь имена кейсов. Сначала план без вызовов. Живая команда использует доступ к моделям, нужны WRITER и GRADER. Ожидается 24 вызова без повторных попыток при неизменном составе.

```sh
OLD=$(mktemp -d)
git archive HEAD:skills/ghostwriter | tar -x -C "$OLD"
# Внеси изменение после сохранения OLD. Если коммит уже сделан, укажи исходный SHA вместо HEAD.
CASES=13,28
pnpm eval --case "$CASES" --variant previous,current --baseline "$OLD" --grade --runs 3 --jobs 1 --dry-run
pnpm eval --case "$CASES" --variant previous,current --baseline "$OLD" --grade --runs 3 --jobs 1 --model "$WRITER" --grader-model "$GRADER"
```

Сопоставь одинаковые номера повторов. Перемешай стороны, оставь вариант ничьей. Покажи отдельно ошибки фактов и рамок, стоимость всех попыток, долю неоценённых и четыре оценки рубрики. При расхождении повторов добавь по два обеим сторонам, не заменяй плохие ответы. Не показывай исполнителям ключи, чужие ответы и резерв. Без доступа к CLI оставь план и явно назови поведение непроверенным.

Принимай, только если стало меньше неверных точных ответов, все пороги, даты и нижние границы сохранились и новый автор подтвердил результат. Если не помогло или появилось хотя бы одно искажение точного условия, закрой опыт, сохрани данные. Согласуй изменения SKILL.md с ARCH-001.
