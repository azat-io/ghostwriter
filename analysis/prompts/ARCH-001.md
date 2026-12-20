# ARCH-001 · Согласовать краткое правило с исключением

Работай в Ghostwriter на свежем main как отдельная сессия Claude Code. Задача — эксперимент. Серьёзность medium, приоритет should, размер M. Редактор теряет интонацию или проверяемую цифру в зависимости от точки входа. Риск — высокий для голоса и статуса утверждения, средний для формата. Зависимости — CTX-001. Сначала проверь их состояние.

## Где искать

Последняя проверенная версия `bacf48d03172cccbb02e3705b5eea85137d987a6`. [Разбор](../01-rules.md) и [данные](../bench/README.md). Сверь приведённый текст с новым main, найди функцию или раздел по содержанию. Если дефект уже устранён, подтверди контрольным тестом и не дублируй исправление.

[`skills/ghostwriter/SKILL.md:232`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/SKILL.md#L232)

```text
- Detection: ask what fact would make a claim true, who measured it, and when
- No source: leave the claim out of your draft; in text you edit, delete a stock
  or weasel claim ("studies show") whole and keep a specific one, named in your
  reply; in either, leave out a reassurance ("no data was lost") that no source
  confirms and the text doesn't support nearby, and ask what check shows it; for
  a claim a source shows still open, say what is known and what isn't
```

[`skills/ghostwriter/rules/unfounded-claims.md:77`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/rules/unfounded-claims.md#L77)

```text
## No Source

When no source confirms or contradicts a claim (the text that makes it is no
source for it), follow the table below. Two kinds of claim don't follow it. For
one a source shows is still open, such as "no customer data was exposed" while
an access-log check runs, give what is known and what isn't
([Plain Facts](euphemisms.md#plain-facts)). For a reassurance about loss,
exposure, safety, or recovery that no source confirms and the text doesn't
support nearby ([Keep Cases](#keep-cases)), such as "no data was lost" alone,
ask the user what check shows it; until they answer, leave it out and say so in
```

[`skills/ghostwriter/rules/syntax.md:169`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/rules/syntax.md#L169)

```text
  string, one-line field (a commit subject, a package description), or run-in
  label ("**Limit.**", "Default: 30 seconds"). In text you edit, a rare
  deliberate fragment at an emotional moment the reader surely shares, as in an
  informal team post, with complete sentences around it; in your own draft,
```

## Воспроизведение и польза

В bench/data/entries.json независимый редактор с краткой версией превратил “Studies show a 15% drop” в “We still need to replicate the result.” Второй сохранил 15% и запросил источник. “Finally.” как авторская пауза тоже сохранилось только при подробной инструкции. Два участника и два контекста смешаны. На полном пакете 115 сохранил число, поэтому это гипотеза, особенно при сокращении.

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

Выбери две развилки и оставь полный текст каждого правила в одном месте. Рядом с действием дай короткое исключение и адрес подробной версии. Не строй генератор всей книги. Сверь граф bench/rules/graph.json, обнови SKILL, соответствующий Keep Cases и одинаковый пример. Удали двусмысленность “Return only the final text” применительно к заметкам автору.

Текст для проверки

> In an edit, keep a specific unverified measurement with its attribution and ask for the source separately. In a new draft, leave the unsupported measurement out. Keep cases: do not use this exception to publish an unsupported safety assurance. Keep a deliberate fragment when its pause carries emphasis.
>
> “Studies show a 15% drop. We still need to replicate it.” → “Studies report a 15% drop. We still need to replicate it.” Ask which studies and what fell. (Author’s unverified note in case 115.)

## Проверка и граница готовности

Проверь оба порядка предъявления на двух новых редакторах. Добавь обратные случаи — выдуманная цифра для Draft без источника, случайный обрыв предложения, явный запрет на примечания. Проверь `pnpm test:skill`. Повтори 115/116 из bench/cases/tasks.json в изолированной копии и сопоставь с 34 и 35.

Запусти `pnpm test` до и после. Код проекта — JavaScript ESM, основная логика в scripts/lib, тесты Vitest. Текст продукта, документация и новые примеры на английском. Не добавляй модельные вызовы в test:*. Зафиксируй базу, diff и команды.

До изменения скопируй каталог скилла за пределы проекта. После изменения сравни его с новой версией. В чистом рабочем дереве новейшего main проверь имена кейсов. Сначала план без вызовов. Живая команда использует доступ к моделям, нужны WRITER и GRADER. Ожидается 48 вызовов без повторных попыток при неизменном составе.

```sh
OLD=$(mktemp -d)
git archive HEAD:skills/ghostwriter | tar -x -C "$OLD"
# Внеси изменение после сохранения OLD. Если коммит уже сделан, укажи исходный SHA вместо HEAD.
CASES=2,21,34,35
pnpm eval --case "$CASES" --variant previous,current --baseline "$OLD" --grade --runs 3 --jobs 1 --dry-run
pnpm eval --case "$CASES" --variant previous,current --baseline "$OLD" --grade --runs 3 --jobs 1 --model "$WRITER" --grader-model "$GRADER"
```

Сопоставь одинаковые номера повторов. Перемешай стороны, оставь вариант ничьей. Покажи отдельно ошибки фактов и рамок, стоимость всех попыток, долю неоценённых и четыре оценки рубрики. При расхождении повторов добавь по два обеим сторонам, не заменяй плохие ответы. Не показывай исполнителям ключи, чужие ответы и резерв. Без доступа к CLI оставь план и явно назови поведение непроверенным.

Остановись на двух примерах, если расход растёт, оба входа по-прежнему расходятся или в черновике появились неустановленные факты. Масштабировать на другие правила только после повторяемого снижения разногласий. Не менять число проходов и порядок чтения в этом опыте.
