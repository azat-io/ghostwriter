# EVAL-003 · Считать стоимость всех попыток

Работай в Ghostwriter на свежем main как отдельная сессия Claude Code. Задача — реализация. Серьёзность medium, приоритет should, размер M. Иначе не сравнить фактическую стоимость двух серий с разным числом сбоев. Риск — низкий для фактов, голоса и области правки текста. Зависимости — BUG-001. Сначала проверь их состояние.

## Где искать

Последняя проверенная версия `bacf48d03172cccbb02e3705b5eea85137d987a6`. [Разбор](../04-evaluation.md) и [данные](../bench/README.md). Сверь приведённый текст с новым main, найди функцию или раздел по содержанию. Если дефект уже устранён, подтверди контрольным тестом и не дублируй исправление.

[`scripts/lib/evaluation/summarize.js:98`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/scripts/lib/evaluation/summarize.js#L98)

```text
    }
    group.failedAttempts += result.failedAttempts?.length ?? 0
    collectUsage(group, result)
    collectUsage(group.grader, result.gradingRun)
  }
  for (let [variant, group] of Object.entries(groups)) {
    let plan = planned[variant]
```

[`scripts/lib/run-evaluations.js:693`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/scripts/lib/run-evaluations.js#L693)

```text
  let workspace
  try {
    signal.throwIfAborted()
    if (previous?.regrade) {
      failedAttempts.push({
        artifacts: await setAside(
          path.join(runDirectory, 'grading'),
          outputDirectory,
        ),
        status: previous.record.gradingRun?.status ?? 'failed',
```

## Воспроизведение и польза

Сценарий flaky. Средние последних попыток равны 11 и 23 входным токенам, журнал даёт 122 и 146 по всем вызовам. При resume метаданные первой оценки теряются. Это синтетические счётчики, не расход рабочей модели. Сохрани нынешнее среднее для ответа без повторов.

## Материалы

В корне checkout убедись, что origin указывает на azat-io/ghostwriter. Получи отчёт отдельно, не переключая ветку. Если передан локальный Git bundle, можно подставить путь к нему вместо origin во второй команде.

```sh
D=$(mktemp -d)
git fetch origin refs/heads/analysis/2026-12
AUDIT=$(git rev-parse FETCH_HEAD)
git show "$AUDIT:analysis/04-evaluation.md" | head -n 15
git archive "$AUDIT" analysis/bench analysis/experiments analysis/examples | tar -x -C "$D"
A="$D/analysis"
```

Сохрани чужие изменения. Работай в отдельной ветке исправления от актуального main. Проверь требования Node и pnpm. Перед опытом установи зависимости через `pnpm install --frozen-lockfile`. Вынеси временные результаты из проекта. Если в твоём checkout есть изменения, создай новый worktree. Не публикуй изменения и не меняй глобальные настройки.

## Изменение

Дай каждой попытке устойчивый ID, роль, статус, время, usage и признак отсутствия usage. Суммируй уникальные попытки по роли в отдельные поля. Кэш уже внутри общего ввода. Отличай ошибку парсинга от ошибки вызова. Запиши счётчик до перемещения каталога, сравни с предыдущим форматом при чтении старой серии.


## Проверка и граница готовности

Сверь `python3 -B "$A/bench/simulator/recount.py"` и `python3 -B "$A/bench/simulator/probe.py" --out "$D/new.json"`. Добавь тест с текущей попыткой плюс архивной, затем повторный resume без новых вызовов. Отдельно проверь нулевое usage и неизвестное. Не дели на число запланированных при цене принятого ответа.

Запусти `pnpm test` до и после. Код проекта — JavaScript ESM, основная логика в scripts/lib, тесты Vitest. Текст продукта, документация и новые примеры на английском. Не добавляй модельные вызовы в test:*. Зафиксируй базу, diff и команды.

Ожидаются 268 входных, включая 12 кэшированных, и 20 выходных в flaky. Для account показать покрытие 3/4 по каждой роли. Откажись от изменения, если архив учтён дважды либо неизвестное стало нулём. Замерь размер дополнительного журнала и время суммирования.
