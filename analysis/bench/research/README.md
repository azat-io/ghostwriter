# Как проверить сравнение

Все исходные редакторские тексты принадлежат dev на [BASE, test/fixtures/regression-tasks.json:6](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/test/fixtures/regression-tasks.json#L6). Для линтеров берём только вставку между разделителями `---`, убираем внешние пробелы и завершаем файл одним LF. Задачи выбраны до получения модельных ответов по общему назначению двух альтернатив — редактура существующей английской прозы. Различаются аудитория, жанр и границы правки. Дополнительные контрольные миниатюры написаны для этого ревью вручную. Модельных ответов в этом каталоге нет.

## Быстрая сверка без сети и моделей

Из корня отчёта с каталогом `analysis` запустите команды ниже. Проверка пересчитывает все строки из предупреждений, сопоставляет координаты двух движков и хеши редакторских троек, проверяет разности. Нужен Python 3.10+.

```sh
B="$PWD/analysis/bench/research"
python3 "$B/verify.py" | diff -u "$B/summary.json" -
```

В [counts.csv](counts.csv) для каждого из 91 входа дан SHA-256 и число сообщений на каждом профиле. Из них десять черновиков dev, 21 первичный контроль из [lint.py](lint.py), ещё 60 текстов в [contrast.csv](contrast.csv) по [отдельному плану](contrast-protocol.md). В [alerts.csv](alerts.csv) есть строка, столбец и совпадение Vale либо сообщение textlint. В [delta.csv](delta.csv) знак минус означает, что после изменения предупреждений стало меньше. Пример `probe-rollback-broken` соответствует строке `rollback` и колонке `broken`. Результат при отсутствии предупреждений виден в counts даже для пустых строк диагностики.

## Линтеры с нуля

Проверено на Linux x86-64, Node 24.22.3, npm 11.19.1. Нужны Git, Bash, tar, curl, sha256sum, доступ к GitHub и npm. Все каталоги временные. Сначала сохраните переменные `B`, `D` из репозитория, где доступны материалы анализа. Новый worktree использует неизменённый BASE. Ни один шаг этого блока не обращается к модели.

```sh
B="$PWD/analysis/bench/research"
D=$(mktemp -d)
git worktree add -b "experiment/compare-$(basename "$D")" "$D/base" bacf48d03172cccbb02e3705b5eea85137d987a6
cd "$D/base"
mkdir sandbox
cd sandbox
bash "$B/get-lint.sh"
python3 "$B/lint.py" ../test/fixtures/regression-tasks.json
for f in alerts counts delta; do cmp "$f.csv" "$B/$f.csv" || exit 1; done
python3 "$B/verify.py" . | diff -u "$B/summary.json" -
```

- [Vale 3.32.0](https://github.com/vale-cli/vale/releases/tag/v3.32.0) по SHA-256 архива Linux, [MIT](https://github.com/vale-cli/vale/blob/25540b75b3156918ac8b83da064c1db8ce318141/LICENSE). Два профиля, [write-good](https://github.com/vale-cli/write-good/tree/a3c1d6bed09b051960073bccb0c822270a8393ed) и [Microsoft](https://github.com/vale-cli/Microsoft/tree/85090e8e628b4a9a4f74bab07303837af52cd155), оба MIT. Microsoft — неофициальная реализация. Показаны все уровни от suggestion, E-Prime выключен для сопоставимости. Фиксированы профили и правила, автоматических замен нет.
- [textlint 16.1.4](https://www.npmjs.com/package/textlint/v/16.1.4), [textlint-rule-write-good 2.0.0](https://www.npmjs.com/package/textlint-rule-write-good/v/2.0.0), [write-good 1.0.8](https://www.npmjs.com/package/write-good/v/1.0.8), все MIT. Версии транзитивных зависимостей и контрольные суммы — [npm-lock.json](npm-lock.json). Установка без lifecycle-скриптов. Обновить перед внедрением в продукт и повторить замеры при смене версий.
- Проверка 20 троек начата после пробной серии. SHA-256 файла contrast.csv до прогона — `3fa5f5503859172c01d0bffbb45dde122eed682ac248cd480f07a893ff6e799f`. Время фиксации по часам машины — 2026-12-20 04:47:41 UTC. Два последовательных запуска lint.py в одном каталоге дали байтово одинаковые таблицы. Это повторяемость одного детерминированного вычисления. Совпадающие координаты не доказывают тождество правил для произвольного Markdown.

## Проверка альтернатив без установки в профиль

Продолжайте из `sandbox`. Скрипт извлекает только каталоги навыков из зафиксированных git-объектов, проверяет SHA-256 файлов. Не добавляйте их в ветку отчёта. Для подготовки пакетов текстовых задач используйте [packet.mjs](../packet.mjs) с путями к исходным, неизменённым инструкциям. Ни один из этих шагов не вызывает модель.

```sh
bash "$B/get-alternatives.sh"
cd "$D/base"
pnpm install --frozen-lockfile
CASES=edit-readme,edit-landing,edit-maintenance-notice,edit-docs-formalism,edit-cli-docs,simplify-onboarding,edit-release-notes,readme-for-office-staff,only-cut-filler-pr,good-runbook-kept
pnpm eval --case "$CASES" --variant current --jobs 1 --effort medium --runs 1 --dry-run
for v in alt1 alt2; do
  pnpm eval --case "$CASES" --variant previous --baseline "$PWD/sandbox/$v" --jobs 1 --effort medium --runs 1 --dry-run
  node "$B/../packet.mjs" "$PWD" "$D/$v-packet" "$PWD/sandbox/$v" test/fixtures/regression-tasks.json 1,4,6,7,12,15,18,33,34,35
done
node "$B/../packet.mjs" "$PWD" "$D/current-packet" "$PWD/skills/ghostwriter" test/fixtures/regression-tasks.json 1,4,6,7,12,15,18,33,34,35
```

[plans.json](plans.json) содержит фактические планы CLI и хеши всех Markdown-файлов методов, кода запроса, корпуса и рубрики. Папка `skill/ghostwriter` в каждом пакете нейтральна по способу подключения. У альтернатив сохранены их исходные YAML и заголовки. Имя пути не совпадает с именем навыка у двух альтернатив. Это проверка принудительного применения через [scripts/lib/evaluation/grading-prompt.js:18–30](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/scripts/lib/evaluation/grading-prompt.js#L18-L30). Выбор навыка по описанию здесь не измерить.

Если восстановится доступ к модели, для независимых сессий **удалите `--dry-run` и укажите одну и ту же `--model "$WRITER"` во всех трёх командах eval**. Это 30 запланированных вызовов исполнителя без судьи, 20 при переиспользовании текущей версии на тех же входах в тех же условиях. Повтор после сбоя может увеличить расход. Храните реальные alternative ID рядом с каталогами, поскольку раннер помечает обе альтернативы как previous. Не запускайте модели для тех же ID повторно при наличии подходящих ответов. Для сравнения на пакетах вместо CLI выдайте каждому исполнителю отдельный каталог пакета и единственный requests.md. При отсутствии места для справочника Strunk обязателен отдельный редактор с полным руководством, его вызов и бюджет учтите отдельно. Недоступное уточнение запишите как реальный вопрос автору. Не подсказывайте недостающие факты. Время, повторы и слепую оценку учитывайте по [общему протоколу](../protocol.md).
