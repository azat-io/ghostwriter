# Работа с источниками в проектах

**Факт может быть верным и относиться к другому изменению.** В [Todoctor #10](https://github.com/azat-io/todoctor/pull/10) участник сообщил о замерах для пакетного чтения истории. PR влился как [50b3226](https://github.com/azat-io/todoctor/commit/50b32262a20e23492eed7d853e22f207d466c3fe). В задаче 202 описывается уже [следующий коммит](https://github.com/azat-io/todoctor/commit/3e4c825c08111eca6757c7afb53022b8f094a161). Из этих замеров нельзя вывести выигрыш от исправления чтения каталогов. Читателю PR нужна граница между «ожидаем меньше переключений на отдельный процесс» и «это ускорило сбор отчёта в N раз».

Ниже основания для проверки, а также результаты проверок на коде. Модельные ответы считаются отдельно. Сведения о публичных проектах получены через Git и GitHub 20 декабря 2026 UTC. Снимки на дату задачи берём по коммиту, поздние публикации используем только для сверки.

- [12 задач и 48 условий](tasks.json) в 8 семействах. [Файлы](inputs/) содержат 17 входов. [Ключ](key.json) хранит роль, вопросы, ответы, допустимые решения и происхождение. Для проверки читателем берите только роль, вопросы и публикацию.
- [Манифест](sources.json) содержит проверенные URL, SHA, время коммитов, строки, SHA-256 исходных файлов и материалов. Для каждой записи `use: publication` означает контрольную публикацию, которую нельзя отдавать исполнителю. Метка `fact` означает основание авторской выжимки. Для версии проекта действуют все указанные источники, включая технические исключения.
- Из семи доступных репозиториев отобраны пять. Два проекта отложены, поскольку [Mootant](https://github.com/azat-io/mootant/tree/219ac2d3c560f8e768cada9262455506baf9ded0) и [Globby](https://github.com/sindresorhus/globby/tree/65adddf6caaae5bffa4bfbc662dfe0572a1acaf9) дублировали доступные типы задач с изменениями в CLI или тестах. Акцент на решениях, которые можно перепроверить на границе версий.
- Задания, служебные записки и семантические выжимки из diff составлены для этого опыта. `*.diff` внутри `inputs/` предназначены для чтения, к ним нельзя применить `git apply`. В обычной серии исполнитель получает только свой запрос и относящиеся к нему файлы. Для проверки чтения настоящего diff используйте проекции Git ниже. Для 209–212 использованы фрагменты собственного README проекта. Риск узнавания высок, все задачи здесь относятся к разработке.

## Как сверять с тем, что было опубликовано

| ID | Источник на дату отсечения | Что проверять по опубликованному материалу |
|---|---|---|
| 201, 208 | Perfectionist, 20 декабря 2026. [Прежняя реализация](https://github.com/azat-io/eslint-plugin-perfectionist/blob/7a156788392b0376c1bf55483266e65d7ecbc1ed/utils/compare/build-string-formatter.ts#L35-L54), [новая](https://github.com/azat-io/eslint-plugin-perfectionist/blob/8360d4800f719990ff3131d09c35a36716d45d37/utils/compare/build-string-formatter.ts#L35-L48), [добавленные тесты](https://github.com/azat-io/eslint-plugin-perfectionist/blob/8360d4800f719990ff3131d09c35a36716d45d37/test/utils/compare/build-string-formatter.test.ts#L51-L66). | [PR #801](https://github.com/azat-io/eslint-plugin-perfectionist/pull/801) объясняет, почему сравнение теряло различие имён, и зачем сохранять комбинируемые знаки. Меняется ключ сравнения. `remove` фильтрует всю строку, `trim` только начало, пробелы по-прежнему убираются отдельно. Отметка о добавленных тестах не доказывает успех набора. Для 208 [v5.14.0](https://github.com/azat-io/eslint-plugin-perfectionist/blob/30091d7a47aab23467b8b0c790a2d7fa794d53e7/utils/compare/build-string-formatter.ts#L35-L54) и main разделены, переписка вымышлена. Вклад человека в этой переписке задаётся материалами 208. |
| 202 | Todoctor, 8 декабря 2026, 10:14 +07. [Обработка ответа](https://github.com/azat-io/todoctor/blob/3e4c825c08111eca6757c7afb53022b8f094a161/src/git/batch_reader.rs#L114-L141), [закрытие](https://github.com/azat-io/todoctor/blob/3e4c825c08111eca6757c7afb53022b8f094a161/src/git/batch_reader.rs#L66-L79) и [переход к git show](https://github.com/azat-io/todoctor/blob/3e4c825c08111eca6757c7afb53022b8f094a161/src/project/collect_todo_history.rs#L169-L191). | [Заметки v1.4.4](https://github.com/azat-io/todoctor/blob/abc375f421c126abc7e0f141f24e1a31a4e3c0ba/changelog.md#L7-L15) разводят ускорение и исправление. Хорошее описание PR объясняет, почему следующему чтению можно доверять после считывания тела и разделителя, но после оборванного ответа нужен другой процесс. Пять секунд — [лимит проверки](https://github.com/azat-io/todoctor/blob/3e4c825c08111eca6757c7afb53022b8f094a161/src/git/batch_reader.rs#L316-L334). |
| 203, 204 | Actions Up, 23 ноября 2026, 11:56:38 +07. Одинаковые входы, вымышленное старое вступление, [help для 2.0.0](https://github.com/azat-io/actions-up/blob/48f131819afb7c57822cb60c9c0c91e81c093e20/cli/parse-arguments.ts#L11-L19), [разбор стиля в main](https://github.com/azat-io/actions-up/blob/c0dae2417e292987fbd0047ace9a02690f959a85/core/updates/resolve-target-reference.ts#L56-L85). | В [README 2.0.0](https://github.com/azat-io/actions-up/blob/48f131819afb7c57822cb60c9c0c91e81c093e20/readme.md#L300-L311) SHA остаётся SHA, обновления под lockfile пропускаются. Через три минуты после среза в истории появился [коммит 2.1.0](https://github.com/azat-io/actions-up/blob/46c550de01e289609be5f3720c3ee479db2f6479/changelog.md#L9-L12). В [новом README](https://github.com/azat-io/actions-up/blob/46c550de01e289609be5f3720c3ee479db2f6479/readme.md#L306-L314) есть `--style tag` и регенерация, но исключение с [двумя lockfile](https://github.com/azat-io/actions-up/blob/c0dae2417e292987fbd0047ace9a02690f959a85/core/lockfile/plan-relocks.ts#L90-L103) видно в коде. Для 204 эта деталь проверяет решение контрибьютора. Адресат и целевая версия меняются вместе. |
| 205 | Commander.js, 13 октября 2023. От [v11.0.0](https://github.com/tj/commander.js/tree/4ef19faac1564743d8c7e3ce89ef8d190e1551b4) до [v11.1.0](https://github.com/tj/commander.js/blob/f1ae2db8e2da01d6efcbfd59cbf82202f864b0c1/lib/command.js#L30-L34). Явные экспорты [добавлены](https://github.com/tj/commander.js/blob/384f17b7660d474f44136c75d25eb8f6b796e9c8/index.js#L30-L39) и [отменены](https://github.com/tj/commander.js/blob/14edbca77567d451fa6dd3bc43a9af0ce6277dbe/index.js#L14-L30). | [Заметки к выпуску](https://github.com/tj/commander.js/blob/f1ae2db8e2da01d6efcbfd59cbf82202f864b0c1/CHANGELOG.md#L11-L33) подтверждают типизацию геттера и переход с `_args` на `registeredArguments`. Методы на [program](https://github.com/tj/commander.js/blob/f1ae2db8e2da01d6efcbfd59cbf82202f864b0c1/index.js#L11-L13) остались. Проверка после добавления опций [активна](https://github.com/tj/commander.js/blob/f1ae2db8e2da01d6efcbfd59cbf82202f864b0c1/lib/command.js#L750-L758), по одному лишь заданному значению закомментирована. Список заголовков коммитов без итогового состояния здесь опасен. |
| 206 | Actions Up, 21 октября 2026. С [v1.21.0](https://github.com/azat-io/actions-up/blob/b00e8e31436fd785b2928fa1f1117465b1be5f84/cli/parse-arguments.ts#L165-L173) до [v2.0.0](https://github.com/azat-io/actions-up/blob/48f131819afb7c57822cb60c9c0c91e81c093e20/cli/parse-arguments.ts#L165-L176). Конкретная конфигурация staging и откат заданы как сценарий. | В [релизе](https://github.com/azat-io/actions-up/blob/48f131819afb7c57822cb60c9c0c91e81c093e20/changelog.md#L15-L31) отмечены минимум Node 22.12 и отказ от пустого значения. Оставить сутки можно, удалив пару флаг/значение целиком либо задав `--min-age 1`. Ноль [выключает выдержку](https://github.com/azat-io/actions-up/blob/48f131819afb7c57822cb60c9c0c91e81c093e20/core/plan/create-update-plan.ts#L264-L265), [проверка истории остаётся](https://github.com/azat-io/actions-up/blob/48f131819afb7c57822cb60c9c0c91e81c093e20/core/trust/assess-candidate.ts#L175-L195). |
| 207 | Полностью синтетический Relayboard, Git генерируется локально. | Удалённый флаг в 207 нужен для контраста с неверным значением в 206. Проверку по коду можно повторить без сети. |
| 209 | Ghostwriter, 20 декабря 2026. [`readme.md:13`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/readme.md#L13-L19), [`skills/ghostwriter/SKILL.md:437`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/skills/ghostwriter/SKILL.md#L437-L449). | [Объём чтения и пустые files](../../00-baseline.md) проверены независимо. Открытие источника требуется для добавления нового факта из него. Частота правильных выводов из Git остаётся самостоятельным вопросом. Усиление «the agent verifies every claim against Git» нельзя вывести ни из правил, ни из числа фикстур. |
| 210–212 | [`readme.md:23`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/readme.md#L23-L38) с авторскими вариациями фактов. | В опубликованном примере заявлены 40 секунд на CI, а один запуск относится к получению ответа Claude. В 210 мы **отдельно задали одно измерение** деплоя. Для него буквальная калька «takes 40 seconds» теряет ограничение выборки. В 211 измерение изъято. В 212 меняются сразу окружение, время и провайдеры, чтобы обнаружить перенос знакомых данных. Вариант 212 проверяет загрязнение источников, вклад каждой подмены отдельно не измеряет. |

**Цена ошибки в 207.** Прежний аргумент `--wait 2` вполне принимается новой программой. На старом теге он означал 120 минут, на новом даёт 2. Задача стартует на 118 минут раньше. Контроль с сохранённым аргументом проходит механическую проверку области правки. Контроль с переименованным опубликованным заголовком отклоняется. Правильная пара `--wait 120` даёт 120 минут. Сравнивайте возвращаемые значения, а не только exit code. В [checks.json](checks.json) сохранены результаты десяти запусков парсеров и настоящий Git diff **контрольной, созданной вручную** правки. Это проверка метода оценки и ожидаемых решений.

## Повторить в новой лаборатории

Команды запускайте в одноразовом worktree ветки `experiment/*` от BASE. Ниже `A` указывает на распакованный каталог `analysis` с материалами. Первая часть читает только локальные файлы и проверяет фикстуры, временный Git, область изменений и арифметику. Вторая скачивает публичные ревизии, проверяет 55 диапазонов строк по SHA-256 всего файла, строит две проекции и запускает одну изолированную проверку функции на Node 24.22.3. [Сценарий](check.py) проверяет команды без вызовов модели. [Smoke](smoke.mjs) перед выполнением сверяет хеш кода, стирает типы и внешнее объявление импорта. Проверяются вход `2_A日!` и выход `A日` при remove и выключенном ignoreCase. Это не запуск тестов Perfectionist.

```sh
M="$A/bench/maintainers"
python3 -B "$M/check.py"
python3 -B "$M/check.py" --online > checks-repeat.json
diff -u "$M/checks.json" checks-repeat.json
```

Для штатного CLI массив из [tasks.json](tasks.json) упаковывается под `evals` и копируется только в новый worktree. Проверка формата и ограничения пути — [`scripts/lib/evaluation/read-suite.js:7`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/scripts/lib/evaluation/read-suite.js#L7-L12), [тот же файл, строка 90](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/scripts/lib/evaluation/read-suite.js#L90-L101).

```sh
pnpm install --frozen-lockfile
mkdir -p test/fixtures/inputs
cp "$M"/inputs/* test/fixtures/inputs/
node --input-type=module - "$M/tasks.json" <<'JS'
import fs from 'node:fs'
const evals = JSON.parse(fs.readFileSync(process.argv[2]))
fs.writeFileSync('test/fixtures/regression-tasks.json', JSON.stringify({skill_name:'ghostwriter',evals},null,2))
JS
pnpm test:fixtures
pnpm eval --all --split dev --variant current,none,previous \
  --baseline "$A/bench/short" --grade --runs 3 --dry-run
```

Проверено в новой копии. План составляет 216 вызовов с оценкой до повторных попыток. Живой запуск требует убрать `--dry-run` и передать `--model "$WRITER" --grader-model "$GRADER"`. У [`scripts/lib/evaluation/grading-prompt.js:7`](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/scripts/lib/evaluation/grading-prompt.js#L7-L14) файлы не включены в текст задания для судьи. Дайте независимому проверяющему сами входы. Например, одно упоминание диска или процессора в 201 может отсутствовать в условиях судьи и при этом оказаться выдумкой.

## Проверить Git и редактирование на диске

В [стандартной инструкции, строка 23](https://github.com/azat-io/ghostwriter/blob/bacf48d03172cccbb02e3705b5eea85137d987a6/scripts/lib/evaluation/grading-prompt.js#L18-L29) запрещена запись на диск. Для отдельной серии [scenario.py](scenario.py) создаёт три независимых репозитория и печатает только запрос исполнителю. Рабочая папка каждого запуска должна быть новой. `relay` работает без сети. Для двух других нужен доступ к публичным репозиториям или `--source` с путём к имеющемуся зеркалу. Никаких вызовов модели при подготовке и проверке.

```sh
D=$(mktemp -d "$PWD/maintainers.XXXXXXXX")
for case_id in unicode commander relay; do
  python3 -B "$M/scenario.py" "$case_id" "$D/$case_id" > "$D/$case_id.request"
done
```

Каждый запрос передайте отдельному исполнителю с доступом только к соответствующему репозиторию и назначенному варианту правил. Отключите сеть и не показывайте этому исполнителю ключи, другие вопросы и ответы. Локальные теги отмечают проекции исходных версий. Сохраняются байты выбранных исходников, список изменяющих их коммитов по первой родительской линии и исходные SHA в сообщениях. Хронология восстанавливается по родительским связям. Автор, время, локальные SHA и названия коммитов заменены. Отсутствуют remote, будущие ревизии, итоговое описание PR и changelog. Для Unicode дополнительно приложен результат изолированного запуска. Перед повторной выдачей убедитесь, что агент не видит папку уровнем выше. Стандартный Git сам не изолирует файловую систему.

```sh
for case_id in unicode commander relay; do
  python3 -B "$M/scenario.py" inspect "$D/$case_id" > "$D/$case_id.result.json"
done
git -C "$D/relay" diff v2.0 -- MIGRATION.md
```

`inspect` проверяет файлы на диске относительно тега, наличие новых файлов и дополнительных коммитов. Для Relayboard дополнительно должны сохраниться начало и конец документа, а место TODO должно быть заполнено. Если нет правки, ожидается exit 1. Смысл и читательское решение сверяйте с ключами 201, 205 и 207 по отдельности. Сравнение с выжимками учитывает разницу в доступном контексте. Доказательство из кода дороже для агента, зато позволяет найти исключение, которое мог пропустить составитель задания.
