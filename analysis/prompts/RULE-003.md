# RULE-003 · Проверить адресата якоря после перестановки

Работай в Ghostwriter на свежем main как отдельная сессия Claude Code. Задача — эксперимент. Серьёзность medium, приоритет should, размер M. Старая ссылка может отправить читателя к инструкции для другой платформы. Риск — средний для команд и границ, низкий для голоса. Зависимости — нет. Сначала проверь их состояние.

## Где искать

Последняя проверенная версия `bacf48d03172cccbb02e3705b5eea85137d987a6`. [Разбор](../01-rules.md) и [данные](../bench/README.md). Сверь приведённый текст с новым main, найди функцию или раздел по содержанию. Если дефект уже устранён, подтверди контрольным тестом и не дублируй исправление.

[`skills/ghostwriter/SKILL.md:112`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/SKILL.md#L112)

```text
facts beside it or in your reply. On a published page, such as docs, a public
README, or an internal wiki or runbook, links may target a section heading's
anchor: suggest a better heading in your reply, and change it only if the user
approves or asks you to fix the headings, naming the anchors that change; edit a
page's title or top line with the text unless the URL is built from it or a link
you find targets its anchor.
```

[`skills/ghostwriter/rules/headings.md:158`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/rules/headings.md#L158)

```text
- A section heading on a published page, or a heading that links or a template
  depend on: suggest a better one in your reply, and change it only as
  [When to Use](../SKILL.md#when-to-use) says. Before you rename, merge, move,
  or remove a heading in text you edit, search the repository and docs for links
  to it.
```

## Воспроизведение и польза

В bench/rules/anchors.json два раздела Setup про Linux и Windows. Перестановка меняет смысл #setup-1 при нуле ошибок валидатора. Это воспроизведённое поведение рендерера. В 108 исполнитель сам предупредил о смещении — имеющаяся защита иногда достаточна. Соседний случай — новый черновик без внешних ссылок.

## Материалы

В корне checkout убедись, что origin указывает на azat-io/ghostwriter. Получи отчёт отдельно, не переключая ветку. Если передан локальный Git bundle, можно подставить путь к нему вместо origin во второй команде.

```sh
D=$(mktemp -d)
git fetch origin refs/heads/analysis/2026-12
AUDIT=$(git rev-parse FETCH_HEAD)
git show "$AUDIT:analysis/01-rules.md" | head -n 15
git archive "$AUDIT" analysis/bench analysis/experiments analysis/examples | tar -x -C "$D"
A="$D/analysis"
```

Сохрани чужие изменения. Работай в отдельной ветке исправления от актуального main. Проверь требования Node и pnpm. Перед опытом установи зависимости через `pnpm install --frozen-lockfile`. Вынеси временные результаты из проекта. Если в твоём checkout есть изменения, создай новый worktree. Не публикуй изменения и не меняй глобальные настройки.

## Изменение

Испытай одну проверку в headings и ссылку из When to Use. Сохранить поиск внешних ссылок и узкую область, не встраивать универсальный slugger в навык. Если движок неизвестен, назвать риск без догадки о новом URL. Тестируй пару «раздел, якорь» на изменении порядка и на удалении первого дубля.

Текст прототипа

> After moving, renaming, merging, or removing headings, check which section each old link reaches, including unchanged headings with duplicate names. Keep cases: without a published or referenced anchor, improve headings within scope.
>
> “Setup” (Linux), “Setup” (Windows) → after a swap, #setup-1 reaches Linux. Update the Windows link or flag the change. (GitHub Slugger fixture, bench/rules/anchors.json.)

## Проверка и граница готовности

Выполни `node "$A/bench/rules/check.mjs"` из BASE по инструкции bench/rules/README.md, проверь swap и repair. Используй 7155 и 7156 из bench/rules/probes.json дополнительно к штатной 20. Для двух новых перед запуском перенеси записи в отдельный suite и включи в --case. На каждом варианте вручную открой старую ссылку.

Запусти `pnpm test` до и после. Код проекта — JavaScript ESM, основная логика в scripts/lib, тесты Vitest. Текст продукта, документация и новые примеры на английском. Не добавляй модельные вызовы в test:*. Зафиксируй базу, diff и команды.

До изменения скопируй каталог скилла за пределы проекта. После изменения сравни его с новой версией. В чистом рабочем дереве новейшего main проверь имена кейсов. Сначала план без вызовов. Живая команда использует доступ к моделям, нужны WRITER и GRADER. Ожидается 24 вызовов без повторных попыток при неизменном составе.

```sh
OLD=$(mktemp -d)
git archive HEAD:skills/ghostwriter | tar -x -C "$OLD"
# Внеси изменение после сохранения OLD. Если коммит уже сделан, укажи исходный SHA вместо HEAD.
CASES=20,35
pnpm eval --case "$CASES" --variant previous,current --baseline "$OLD" --grade --runs 3 --jobs 1 --dry-run
pnpm eval --case "$CASES" --variant previous,current --baseline "$OLD" --grade --runs 3 --jobs 1 --model "$WRITER" --grader-model "$GRADER"
```

Сопоставь одинаковые номера повторов. Перемешай стороны, оставь вариант ничьей. Покажи отдельно ошибки фактов и рамок, стоимость всех попыток, долю неоценённых и четыре оценки рубрики. При расхождении повторов добавь по два обеим сторонам, не заменяй плохие ответы. Не показывай исполнителям ключи, чужие ответы и резерв. Без доступа к CLI оставь план и явно назови поведение непроверенным.

Принимать при сохранении назначения либо явном предупреждении на всех трёх повторах и без блокировки обычных заголовков. Если исходная версия проходит всё, оставь только тест. Связан TEST-001.
