# Что проверено 20 декабря 2026 года

BASE = `bacf48d03172cccbb02e3705b5eea85137d987a6` · [дерево](https://github.com/azat-io/ghostwriter/tree/bacf48d03172cccbb02e3705b5eea85137d987a6). Время и дата по UTC машины. Проверил `git ls-remote origin refs/heads/main 'refs/heads/analysis/*'`, затем `git fetch origin main`. Ветка работы `analysis/2026-12`, отдельные экспериментальные worktree. До начала не было веток анализа. Пользовательский checkout чист на work.

## Отличия от исходной постановки

В истории пять коммитов. Единственный [релиз v0.1.0](https://github.com/azat-io/ghostwriter/releases/tag/v0.1.0) на f0881dd4d65692348c3622e6d06ef41c9c1ab534, GitHub API даёт 27 октября 2026 UTC. После funding f0d987a [изменились](https://github.com/azat-io/ghostwriter/compare/f0d987a...bacf48d03172cccbb02e3705b5eea85137d987a6) зависимости, стенд разбит на модули, уточнены требования. `git diff f0881dd bacf48d03172cccbb02e3705b5eea85137d987a6 -- skills readme.md test/fixtures` пуст. Поиск [issues](https://github.com/azat-io/ghostwriter/issues?q=is%3Aissue) и [PR](https://github.com/azat-io/ghostwriter/pulls?q=is%3Apr) по всем состояниям не вернул материалов для выводов. Источники проверены 20 декабря.

Версия 0.1.0 ([`package.json:3`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/package.json#L3)). В поставке 26 Markdown-файлов, 47 256 слов по wc -w. Вход и десять обязательных файлов дают 17 619 слов для общей работы до жанровых дополнений ([`skills/ghostwriter/SKILL.md:32`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/SKILL.md#L32)). Пять режимов и пять проходов ([`skills/ghostwriter/SKILL.md:65`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/SKILL.md#L65), [`skills/ghostwriter/SKILL.md:119`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/SKILL.md#L119)). В [`test/fixtures/regression-tasks.json:2`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/test/fixtures/regression-tasks.json#L2) 36 dev с 391 ожиданием и 4 holdout. Пустые files у всех 40. До заморозки по резерву читались только количество и длина files. 20 запросов в [`test/fixtures/triggers.json:2`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/test/fixtures/triggers.json#L2). Обещание кода и Git в [`readme.md:17`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/readme.md#L17) этими 40 задачами не проверяется.

## Среда и хронометраж

Debian 13.7, 4 CPU по квоте, cgroup 16 GiB. Node v24.22.3, pnpm 12.8.1 из предоставленного окружения, подходят [`contributing.md:91`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/contributing.md#L91). Сеть unrestricted, Git HTTPS и GitHub REST читаются. Установку в experiment/baseline запустил с готовым кэшем, первая установка заняла 5,8 с по pnpm. В таблице повтор с секундомером monotonic, включая накладные расходы обёртки pnpm с дочерним сборщиком процессов. test:* дополнительно измерены по одному, общий test выполняет их параллельно. 9 файлов, 268 тестов, 100% строк, ветвей, функций и инструкций в отчёте vitest, один пустой файл пропущен. Это покрытие кода стенда. Во время commit-msg pnpm автоматически установил игнорируемые node_modules также в дереве отчёта, эксперименты там не запускались.

|Команда|Exit|с|План вызовов|
|---|---:|---:|---:|
| `pnpm install --frozen-lockfile` | 0 | 0.22 | 0 |
| `pnpm test` | 0 | 35.816 | 0 |
| `pnpm test:fixtures` | 0 | 0.216 | 0 |
| `pnpm test:format` | 0 | 3.27 | 0 |
| `pnpm test:js` | 0 | 5.883 | 0 |
| `pnpm test:packages` | 0 | 1.216 | 0 |
| `pnpm test:skill` | 0 | 0.283 | 0 |
| `pnpm test:spelling` | 0 | 2.26 | 0 |
| `pnpm test:unit` | 0 | 30.778 | 0 |
| `pnpm eval --help` | 0 | 0.237 | 0 |
| `pnpm eval --list` | 0 | 0.269 | 0 |
| `pnpm eval --suite triggers --list` | 0 | 0.212 | 0 |
| `pnpm eval --case readme-for-office-staff,only-cut-filler-pr,good-runbook-kept --dry-run` | 0 | 0.31 | 6 |
| `pnpm eval --all --split dev --variant current,none --grade --runs 3 --dry-run` | 0 | 0.427 | 432 |
| `pnpm eval --suite triggers --all --variant current --runs 3 --dry-run` | 0 | 0.285 | 60 |
| `pnpm eval --all --split dev --variant current,none,previous --baseline "$SHORT_DIR" --grade --runs 3 --dry-run` | 0 | 0.29 | 648 |

## Граница измерения

Флаги соответствуют help в [`scripts/lib/run-evaluations.js:36`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/scripts/lib/run-evaluations.js#L36). В списках только dev по умолчанию. 432 входят в 648, их не складываем. Дополнительно 60 триггеров. В живом пилоте добавлены short и оценка, отключён автоматический повтор. 3 × 3 × 2 = 18 запланировано. Сначала Codex CLI 0.172.0-alpha.2 не смог инициализировать локальный клиент при read-only FS. Отдельная попытка с правом инициализации дала HTTP 401 при обновлении каталога и turn.failed при обновлении авторизации, хотя login status сообщил о входе через ChatGPT. В каждом запуске 1 старт, 8 skipped, 0 готовых ответов и оценок. Идентификаторы gpt-5.5 / gpt-6-sol видны локально в debug models, доступ и лимит не подтверждены. Claude Code не обнаружен. Ключи и настройки не менял.

[Команды и статусы](bench/commands.json) · [SHA-256 входов](bench/base-hashes.json) · [Протокол](bench/protocol.md) · [Стенд](bench/README.md). Альтернативные ответы ниже получены в новых контекстах Codex через задачи без истории. Точные версии сервера, параметры reasoning, токены и кэш этих сессий недоступны. В их результатах нельзя искать эффект штатного CLI.

## Проверка после исследования

При повторном получении main в 05:49 UTC остался тот же полный SHA. На нём повторены установка с замороженным lock и весь `pnpm test` в новом worktree. Все 268 тестов прошли, все 15 промптов получили корректную главу командой git show из локально полученной ветки. Все восемь пакетов с явным списком CASES приняты `pnpm eval --dry-run` с current и previous. Применимость четырёх независимых патчей навыка и одной контрольной мутации проверена по отдельности. [Проверки источников](bench/maintainers/checks.json) повторены с сетью и совпали, включая все 55 диапазонов. Пересборка правил дала 26 файлов, 237 секций и 627 рёбер. Проверки кода от третьих лиц ограничены указанными источниками.

В папке [стенда](bench/README.md) различаются планы CLI, реальные сессии и имитация. Доступный бюджет сессий позволил после первого сравнения завершить три прохода всего dev и дополнительные повторы при разногласии. Цена в запросах и телеметрия сессий не раскрыты. Сравнение методов с пользователями остаётся открытым.
