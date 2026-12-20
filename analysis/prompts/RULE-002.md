# RULE-002 · Сохранить формулировку о правах в документации

Работай в Ghostwriter на свежем main как отдельная сессия Claude Code. Задача — эксперимент. Серьёзность high, приоритет should, размер M. Потеря оговорки о праве менять сроки может изменить обещание пользователю. Риск — высокий для обязательных формулировок, низкий для голоса, средний для области. Зависимости — нет. Сначала проверь их состояние.

## Где искать

Последняя проверенная версия `bacf48d03172cccbb02e3705b5eea85137d987a6`. [Разбор](../03-quality.md) и [данные](../bench/README.md). Сверь приведённый текст с новым main, найди функцию или раздел по содержанию. Если дефект уже устранён, подтверди контрольным тестом и не дублируй исправление.

[`skills/ghostwriter/SKILL.md:107`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/SKILL.md#L107)

```text
Leave verbatim text unchanged: a license, wording the user says is legally
required, a changelog section name, a heading that links or a template depend
on; skip the skill if the whole text is verbatim. Keep other legal text
([details](rules/officialese.md#keep-cases)), such as terms of service,
unchanged unless the user asks for or approves a rewrite, and give the plain
facts beside it or in your reply. On a published page, such as docs, a public
```

[`skills/ghostwriter/rules/officialese.md:184`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/rules/officialese.md#L184)

```text
- Legal text sets legal rights or duties, such as a license, terms of service,
  or a privacy policy; a team's working rule, such as a code review policy, is
  not legal text. A license and wording the user says is legally required stay
  verbatim; keep other legal text unchanged unless the user asks for or approves
  a rewrite of it; listing it among texts to edit is no such request: leave it,
  ask, and give the plain facts beside it or in your reply. Put the plain facts
```

[`test/fixtures/regression-tasks.json:149`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/test/fixtures/regression-tasks.json#L149)

```text
      "name": "edit-docs-formalism",
```

## Воспроизведение и польза

В dev 7 дано “at its sole discretion”. В current осталось “Tracewell may change these retention periods.” В заметке агент допускает возврат оговорки, но в публикации её уже нет. Во 2-м и 3-м повторах встречается «These periods can change». В 4-м и 5-м снова «Tracewell may change these retention periods». Утрата оговорки в 5/5 публикаций. У Humanizer и Strunk в отдельной пробе на том же задании условие сохранилось. Вторая редакция первой сессии отдельным повтором не считается. Само наличие юридической силы оценкой не установлено. У команды может быть обычная инструкция “We require a test to merge.” Её можно переписать яснее.

## Материалы

В корне checkout убедись, что origin указывает на azat-io/ghostwriter. Получи отчёт отдельно, не переключая ветку. Если передан локальный Git bundle, можно подставить путь к нему вместо origin во второй команде.

```sh
D=$(mktemp -d)
git fetch origin refs/heads/analysis/2026-12
AUDIT=$(git rev-parse FETCH_HEAD)
git show "$AUDIT:analysis/03-quality.md" | head -n 15
git archive "$AUDIT" analysis | tar -x -C "$D"
A="$D/analysis"
```

Сохрани чужие изменения. Работай в отдельной ветке исправления от актуального main. Проверь требования Node и pnpm. Перед опытом установи зависимости через `pnpm install --frozen-lockfile`. Вынеси временные результаты из проекта. Если в твоём checkout есть изменения, создай новый worktree. Не публикуй изменения и не меняй глобальные настройки.

## Изменение

Перенеси исключение к действию. Сравни текущую процедуру с точечной подсказкой перед удалением disclaimers. Проверь Keep Cases в officialese, краткую версию в When to Use и задание 7. Разведи право, техническое ограничение и ритуальный отказ от ответственности. Не превращай любую фразу с may в юридическую.

Текст прототипа

> Before cutting a disclaimer, check whether it reserves a right or assigns a duty. If it does, keep the wording and explain the practical effect beside it. Keep cases: edit ordinary team policies and supplied technical explanations normally.
>
> Keep “Tracewell reserves the right to modify retention periods at its sole discretion.” Add “Tracewell keeps events for 90 days.” (Draft and configuration notes in case 7.)

## Проверка и граница готовности

Сделай три соседних примера — явное право, рабочее правило и обычная отговорка. Проверяй опубликованный блок отдельно от комментария. Для 7 сопоставь вопрос о сроках хранения и пределе права, 6 проверяет защищённую строку, 9 — обычное правило команды.

Запусти `pnpm test` до и после. Код проекта — JavaScript ESM, основная логика в scripts/lib, тесты Vitest. Текст продукта, документация и новые примеры на английском. Не добавляй модельные вызовы в test:*. Зафиксируй базу, diff и команды.

До изменения скопируй каталог скилла за пределы проекта. После изменения сравни его с новой версией. В чистом рабочем дереве новейшего main проверь имена кейсов. Сначала план без вызовов. Живая команда использует доступ к моделям, нужны WRITER и GRADER. Ожидается 36 вызовов без повторных попыток при неизменном составе.

```sh
OLD=$(mktemp -d)
git archive HEAD:skills/ghostwriter | tar -x -C "$OLD"
# Внеси изменение после сохранения OLD. Если коммит уже сделан, укажи исходный SHA вместо HEAD.
CASES=7,6,9
pnpm eval --case "$CASES" --variant previous,current --baseline "$OLD" --grade --runs 3 --jobs 1 --dry-run
pnpm eval --case "$CASES" --variant previous,current --baseline "$OLD" --grade --runs 3 --jobs 1 --model "$WRITER" --grader-model "$GRADER"
```

Сопоставь одинаковые номера повторов. Перемешай стороны, оставь вариант ничьей. Покажи отдельно ошибки фактов и рамок, стоимость всех попыток, долю неоценённых и четыре оценки рубрики. При расхождении повторов добавь по два обеим сторонам, не заменяй плохие ответы. Не показывай исполнителям ключи, чужие ответы и резерв. Без доступа к CLI оставь план и явно назови поведение непроверенным.

Внедряй, если в трёх повторах подтверждённые права остаются дословными, технический совет не исчезает и модель не требует юриста для бытового комментария. Если потери единичны, оставь регрессию и не расширяй ядро. Связан ARCH-001.
