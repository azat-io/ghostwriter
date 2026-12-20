# EVAL-002 · Отделить неизвестное чтение от пропуска

Работай в Ghostwriter на свежем main как отдельная сессия Claude Code. Задача — реализация. Серьёзность medium, приоритет must, размер M. От метода чтения меняется измеренная точность выбора. Риск — низкий для фактов, голоса и области правки текста. Зависимости — нет. Сначала проверь их состояние.

## Где искать

Последняя проверенная версия `bacf48d03172cccbb02e3705b5eea85137d987a6`. [Разбор](../04-evaluation.md) и [данные](../bench/README.md). Сверь приведённый текст с новым main, найди функцию или раздел по содержанию. Если дефект уже устранён, подтверди контрольным тестом и не дублируй исправление.

[`scripts/lib/evaluation/observe-skill-read.js:12`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/scripts/lib/evaluation/observe-skill-read.js#L12)

```text
    let lines = command.output?.split(/\r?\n/u) ?? []
    let matches =
      lines.some(line => line.trim() === `name: ${metadata.name}`) &&
      lines.includes(metadata.firstHeading)
    let mentionsSkill = body.includes('SKILL.md')
    if (READ_COMMAND.test(body)) {
      if (mentionsSkill && matches) {
        return { evidence: command.command, observed: true }
      }
      continue
    }
    /**
```

[`scripts/lib/evaluation/observe-skill-read.js:25`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/scripts/lib/evaluation/observe-skill-read.js#L25)

```text
     */
    if (NON_READ_COMMAND.test(body)) {
      continue
    }
    if (mentionsSkill || matches) {
      unknown = command.command
    }
  }
  if (unknown) {
```

## Воспроизведение и польза

Контроль bench/ux/observer.json. Один и тот же SKILL.md побайтно восстановлен во всех 48 пробах. cat дал 16 true, cat -n дал 16 false, awk 1 дал 16 null. В симуляторе составная команда с ls тоже выглядит как пропуск. Настоящее отсутствие чтения — другой случай. Считать любое упоминание файла активацией нельзя.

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

Раздели метки observed, not observed, inconclusive и ошибку исполнения. Нормализуй номера строк для подтверждённого cat -n, обрабатывай смешанные команды консервативно. Сохрани доказательство и не считай найденное имя доказательством полного чтения. Обнови документацию, покажи старый счёт рядом с новым, не переименовывай без предупреждения поля существующих отчётов.


## Проверка и граница готовности

Выполни `python3 -B "$A/bench/ux/observe.py"` в чистом одноразовом checkout и проверь соответствие с контрольным JSON. Добавь Vitest на cat, cat -n, awk, ls && cat, echo, grep и ошибку команды. Проверь `pnpm eval --suite triggers --all --variant current --runs 3 --dry-run`. Живой контроль при доступе — замени --dry-run на --model "$WRITER" (60 вызовов), вручную сверь неопределённые трассы, повтори на исходной версии с теми же настройками.

Запусти `pnpm test` до и после. Код проекта — JavaScript ESM, основная логика в scripts/lib, тесты Vitest. Текст продукта, документация и новые примеры на английском. Не добавляй модельные вызовы в test:*. Зафиксируй базу, diff и команды.

Критерий — ни одного доказанного полного чтения среди false и ни одного успешного echo среди true, доля unknown раскрыта. Не внедряй, если все пропуски просто перекочевали в unknown. Сравни время обработки одних и тех же трасс. Согласуй параллельные правки файла с EVAL-001.
