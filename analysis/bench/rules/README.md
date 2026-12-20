# Как воспроизвести раздел 1

Работать в одноразовом worktree от BASE с Node по требованиям проекта, pnpm 12, Python 3.12, npm 11 и Git 2.56. Код не обращается к моделям. В новом клоне сначала получите ветку отчёта, если её ещё нет. Ни одна команда не меняет исходный checkout.

```sh
BASE=bacf48d03172cccbb02e3705b5eea85137d987a6
T=$(mktemp -d)
git archive analysis/2026-12 analysis/bench/rules | tar -xf - -C "$T"
R="$T/analysis/bench/rules"
git worktree add -b experiment/rules-repeat-$$ "$T/lab" "$BASE"
cd "$T/lab"
pnpm install --frozen-lockfile
node "$R/build.mjs" "$T/rebuilt"
for name in graph registry probes examples
do
  cmp "$T/rebuilt/$name.json" "$R/$name.json"
done
node "$R/check.mjs" > "$T/anchors.json"
cmp "$T/anchors.json" "$R/anchors.json"
python3 "$R/git-examples.py"
python3 "$R/npm-example.py"
python3 "$R/arithmetic.py"
python3 "$R/mutations.py" > "$T/mutations.json"
cmp "$T/mutations.json" "$R/mutations.json"
git status --short
```

Для удалённой ветки без локального имени замените в git archive имя ветки на FETCH_HEAD после `git fetch origin analysis/2026-12`. Скрипт mutations.py требует чистую ветку experiment/* на BASE, временно меняет английские файлы, выполняет проверки и возвращает своё изменение в исходное состояние. Git, npm, Python и проверка якорей используют собственные синтетические данные. Версии инструментов в выводе могут отличаться. Для сопоставления важны значения и выход assert, а не бинарная идентичность номера версии.

**Опциональная серия поведенческих проверок.** Используйте тот же одноразовый worktree до добавления других корпусов. Скрипт prepare.py требует неизменённый исходный набор. Следующие команды только расширяют локальную фикстуру и считают план. На BASE проверено 97 задач после добавления, из них 57 дополнительных, триггеров по-прежнему 20.

```sh
python3 "$R/prepare.py"
pnpm test:fixtures
MODES=mode-point,mode-edit,mode-restructure,mode-draft,mode-review
pnpm eval --case "$MODES" --variant current,none --runs 3 --dry-run
```

План равен 30 вызовам исполнителя. Чтобы запустить, уберите `--dry-run` и укажите `--model "$WRITER"` при наличии настроенного Codex. Ещё 30 вызовов добавит `--grade --grader-model "$GRADER"`, без повторных попыток. Пробы парных границ имеют имена rule-ИМЯ-ФАЙЛА-change и rule-ИМЯ-ФАЙЛА-protect, две дополнительные для ссылок — rule-headings-rename и rule-headings-swap. По одной составной проверке на задачу. Их нельзя смешивать с основным корпусом для оценки доли отдельных ожиданий.

## Происхождение и ограничения

- [build.mjs](build.mjs) читает только Git-объекты BASE для скилла. Использует marked и github-slugger из проекта. Координаты соответствуют началу ссылки. Схема настроена на этот снимок без форматированных заголовков. Она проверяет существование целевого узла и не учитывает внешние адреса и почту.
- [catalog.psv](catalog.psv) — исходная ручная разметка и оригинальные англоязычные задания с ключами, разделитель `|`. [registry.json](registry.json) даёт домашнюю строку, место исключения, пересказ, прямые ссылки, тематический dev и имя пары в [probes.json](probes.json). Секции в [graph.json](graph.json) индексированы через путь и фрагмент. Классификация ссылок проводится по месту в инструкции. Поля routes задают иллюстративные входы, включая сокращённое описание длинного руководства, и выбранные полные файлы. Это не журнал модели.
- [example-notes.psv](example-notes.psv) задаёт вручную отмеченное основание каждого верхнеуровневого пункта со стрелкой. Скрипт сверяет это множество с исходником. Категории [examples.json](examples.json) и результаты проверок разобраны в [разделе 1](../../01-rules.md).
- [anchors.json](anchors.json), [mutations.json](mutations.json), [git-examples.json](git-examples.json), [npm-example.json](npm-example.json) и [arithmetic.json](arithmetic.json) — результаты исполнения контрольных опытов. Исходный рубрикатор не использовался. Моделей в этой части нет.
