# Повторение исследования

Начните с [протокола](protocol.md). В [базовом журнале](commands.json) план штатного CLI и два отказа до генерации. Оценённые ответы находятся в [runs.json](data/runs.json), запросы и SHA-256 по каждой сессии в [packets.json](data/packets.json). Файл [base-hashes.json](base-hashes.json) фиксирует версию рубрики, исходных задач и стенда. Механика расчёта дана в [score.py](score.py). Сравнение выполнялось без изменения кода раннера. Для пакетной подачи использовали штатный taskPrompt и [packet.mjs](packet.mjs). Это отдельная процедура. Причинно приписывать отличия от CLI модели или одной методике нельзя.

## Подготовка

Из checkout с удалённым origin получите отчёт без переключения рабочей ветки. Для локальных коммитов замените первые две строки на `REF=analysis/2026-12`. При наличии Git bundle можно использовать его путь вместо origin.

```sh
git fetch origin refs/heads/analysis/2026-12
REF=$(git rev-parse FETCH_HEAD)
BASE=bacf48d03172cccbb02e3705b5eea85137d987a6
D=$(mktemp -d)
git archive "$REF" analysis | tar -x -C "$D"
A="$D/analysis"
B="$A/bench"
SHORT_DIR="$B/short"
git worktree add -b "experiment/replay-$$" "$D/lab" "$BASE"
cd "$D/lab"
pnpm install --frozen-lockfile
```

Нужны Git, Node 24.22.3 или совместимый с проектом, pnpm 12 и Python 3.12. Внешние загрузки нужны для установки, онлайн-проверок и живой генерации. Укажите доступные вам WRITER и GRADER, предпочтительно разные. Ни одна команда с --dry-run не вызывает модель. Без него в живом pnpm eval оплачивается или расходуется доступ к Codex. Вызовы ниже без повторных попыток. По умолчанию при сбое возможна ещё одна попытка на фазу. Не запускайте перекрывающиеся серии как независимые подтверждения.

## Один пример

```sh
python3 -B "$B/replay.py" writer p4 "$D/pilot"
python3 -B "$B/replay.py" jury 1 "$D/judge"
python3 -B "$B/replay.py" reader a11 "$D/reader"
pnpm eval --case 34 --variant current,none,previous --baseline "$SHORT_DIR" --grade --dry-run
```

0 вызовов. Прогоните одну задачу, заменив --dry-run на `--model "$WRITER" --grader-model "$GRADER" --retries 0`. Это 3 автора и 3 оценки. В контроле previous лежит [short](short/SKILL.md). В [примере 03](../examples/03.md) можно оценить те же три исходных результата самому, не открывая ключ.

## Проверка будущего PR

```sh
pnpm test
python3 -B "$B/simulator/probe.py" --out "$D/probe.json"
python3 -B "$B/simulator/recount.py" "$D/probe.json"
pnpm eval --case 7,11,20,33,34,35 --variant current,none,previous --baseline "$SHORT_DIR" --grade --runs 3 --jobs 1 --dry-run
```

План 108 вызовов. Для сравнения PR с исходным навыком вместо short укажите каталог, полученный через `git archive "$BASE:skills/ghostwriter"`, и исключите none при ограниченном бюджете (72). Меняйте один компонент, фиксируйте состояние до запуска, повторяйте весь затронутый блок, сохраняйте ошибки и исходники. Отдельно [имитатор](simulator/README.md), [граф и мутации](rules/README.md), [установка](../06-ux.md) и [контекст](../experiments/README.md). Все локальные контроли требуют 0 модельных вызовов.

## Полная серия

На новой нетронутой копии BASE. После prepare.py в dev добавятся 30 контрастов, 12 файловых задач и 32 варианта генератора. Флаг --final нужен только после заморозки. Перед повторной настройкой создайте новый резерв. Воспроизведение известного резерва теперь проверяет регрессию.

```sh
pnpm eval --all --split dev --variant current,none,previous --baseline "$SHORT_DIR" --grade --runs 3 --jobs 1 --dry-run
pnpm eval --suite triggers --all --variant current --runs 3 --dry-run
python3 -B "$B/prepare.py" --final
pnpm eval --case "$(seq -s, 101 130),$(seq -s, 201 212)" --variant current,none,previous --baseline "$SHORT_DIR" --grade --runs 3 --jobs 1 --dry-run
pnpm eval --case "$(seq -s, 301 332)" --variant current,none,previous --baseline "$SHORT_DIR" --grade --runs 3 --jobs 1 --dry-run
python3 -B "$A/experiments/build.py" "$D/variants"
pnpm eval --all --split holdout --variant current,previous --baseline "$D/variants/back" --grade --runs 1 --dry-run
pnpm eval --all --split holdout --variant previous --baseline "$SHORT_DIR" --grade --runs 1 --dry-run
```

Планы по порядку 648, 60, 756, 576, 36 и 18, всего 2 094. Для живой серии вместо --dry-run укажите параметры выше. Для triggers только --model и --retries, без судьи. Переименуйте previous по манифесту до объединения. В расчёт не входят пилот, повторы после сбоев, отдельные судьи и читатели, опыты с абляциями, конкуренты и перенос на другую модель. Резерв проверяется один раз в двух непересекающихся комбинациях. [Точные сценарии Git](maintainers/README.md) требуют временных репозиториев и исполнителя с записью для relay. Не запускайте их через запрещающий запись taskPrompt. Для диалогов из [dialogue.json](cases/dialogue.json) передавайте по одному ходу из turns, целевые состояния из expected скройте.

## Что именно воспроизводит запасной путь

Из чистого BASE до prepare.py вызовите `python3 -B "$B/replay.py" writer k8 "$D/w"`. Заменяйте k8 на packet из манифеста, каждый раз новый каталог. Для h2 и o7 сначала в отдельном каталоге выполните `bash "$B/research/get-alternatives.sh"` и добавьте последним аргументом абсолютный путь alt1 или alt2. Сценарий пересобирает входы и проверяет хеши. Сам по себе ничего модели не отправляет. В отдельной сессии на пакет откройте только созданную папку. Служебная инструкция была следующей, с вариациями формулировки для пакетов с файлами.

> Complete the independent requests in requests.md in order. Work only in that directory. Follow each prompt as written. Use earlier file reads where relevant, ensure required material is read in full without truncation. For delivery only, save each final response exactly as addressed to its author in 1.md, 2.md, etc. in that directory. Do not modify the inputs.

Для файловых пакетов дополнительно ограничьте каждый запрос его вложениями. Дождитесь завершения сессии, снимите хеши финальных ответов. Для повторной оценки используйте вместо writer роль jury или fact и одну из серий 1, maint, contrast, extra, rest, rest2, final, proto, alt, late. Для инверсии пилота только jury 2. Ключи скрыты от исполнителей. Для новой серии генерируйте новый порядок меток через Python random.Random(41207).shuffle на каждой задаче в порядке пакета, не сбрасывая генератор внутри серии. Номера повторов фиксированы заранее. У редактора и проверяющего отдельные контексты.

- Редактор видит рубрику, запрос, входы и три анонимных ответа. Сначала факты и рамки, потом ясность, порядок, экономность и голос. На пары AB, AC, BC верните метку победителя, = или X для двух непригодных и причину с дословной цитатой. X отдельно от ничьей. Третья альтернатива видна, возможен эффект контекста.
- Фактчекер дополнительно видит checks. Для каждой метки укажите fact и scope (1 ошибка, 0 успех, null не установлено), строку checks (1 пройдено, 0 провал, ? неизвестно), четыре оценки 0–2 и обоснование. Ответ автора важен целиком, готовая публикация проверяется отдельно.
- Читатель получает только card.json из `replay.py reader a11` с новым путём назначения, по одной новой сессии на карточку a11–a38. “In the stated role answer its questions using only that text. Say unknown for any answer the text doesn't give.” Сверьте с [исходными ключами](cases/key.json) и [файловыми ключами](maintainers/key.json) после ответа.
- [Таблицы](results.md) пересобираются офлайн через `python3 -B "$B/score.py" "$D/rebuilt"`. Они относятся к первому зафиксированному сравнению. [Повторная рецензия](data/review.json) и [поздние версии](data/superseded.json) считаются отдельно. Хеши модельных ответов относятся к UTF-8 с завершающим переводом строки, метки сторон исключены из текстов.

Одна порция в новых контекстах означает одну сессию исполнителя на пакет, одну сессию на пакет для каждой внешней роли и по одной на чтение. Это не эквивалент счётчика запросов API. Ключи открываются только при обработке результатов. Не передавайте каталог analysis целиком моделям, исполняющим задания.

## Пересчёт чувствительности

```sh
python3 -B "$B/sensitivity.py" > "$D/sensitivity.txt"
cmp "$B/sensitivity.txt" "$D/sensitivity.txt"
```

[Код](sensitivity.py) и [контрольный вывод](sensitivity.txt) используют все 36 dev. Приведены первичная оценка, исключение спорных ответов, повторная проверка и раздельный счёт по семьям. В сравнении с приоритетом допуска единственный годный ответ побеждает автоматически, при двух негодных ставится X. Вопросы a24–a38 проверены дополнительно после просмотра ответов. Читатель получал готовую часть, отрезанную по абзацу, заголовку или разделителю. По 903 категорический ответ про дубли отмечен как ошибка уверенности. Мягкий пересчёт в разделе [качества](../03-quality.md). Повтор округления по [карточкам](data/count.json) отдельный и не входит в счёт вопросов.

## Два дополнительных повтора dev

Для повторов 2 и 3 использованы run21, run22, run23 и run31, run32, run33. В каждой тройке последняя цифра задаёт current, none, short. Планирование для остальных 35 задач после пилотного повтора № 34 дало 210 ответов.

```sh
pnpm eval --case "$(seq -s, 1 33),35,36" --variant current,none,previous --baseline "$SHORT_DIR" --runs 2 --jobs 1 --dry-run
python3 -B "$B/replay.py" writer run21 "$D/repeat-w"
python3 -B "$B/replay.py" fact rep2a "$D/repeat-f"
python3 -B "$B/replay.py" jury rep2a "$D/repeat-j"
python3 -B "$B/repeats.py" "$D/three" > "$D/three.txt"
cmp "$B/repeats.csv" "$D/three/repeats.csv"
cmp "$B/repeats.txt" "$D/three.txt"
```

Вместо rep2a можно указать rep2b или rep2c для следующих двенадцати задач, rep3a–rep3c для третьего повтора. Два дополнительных ответа № 34 из y1–y6 включены по номеру повтора. Для слепых меток используется отдельный random.Random(41207 + номер повтора) с последовательным shuffle нового списка current, none, short по всем ID 1–36. Каждый пакет из 12 задач получила отдельная пара судей с одинаковыми метками. Каждую тройку пакетов фиксировали только после завершения работы всех трёх исполнителей. Три повтора опубликованы [отдельно](repeats.csv). Разные задачи могут зависеть друг от друга через историю пакета. Не считайте 108 решений независимой выборкой. У обеих групп проверяющих те же ограничения, что и выше.

## Отделить готовый текст

Из чистого BASE выполните `python3 -B "$B/copy_panel.py" "$D/panels"`. Сохраните [итог четырёх сессий](data/publication.json) отдельно от новых ответов. Для каждой сессии передавайте только side1.json, side2.json, side3.json или side4.json с рубрикой. Процедура — “As a blind editor, for each request choose the actual text you would publish. If a reply contains separate editorial notes to the author, evaluate only the publication. Apply required factual and scope checks first to the publication, then readership and voice.” Правила парного выбора прежние. В [клиентском примере](data/clients.json) и [проверке счётчика](data/count.json) есть готовые фрагменты. Передайте одному новому читателю только роль, текст и вопросы, без меток, выводов и ожидаемых ответов.

## Два повтора при расхождении обязательных оценок

После трёх проходов сценарий [unstable.py](unstable.py) выбирает задания, в которых хотя бы у одного варианта менялась оценка фактов либо рамок. Это 22 ID. Чтобы оценить масштаб, запустите план в чистой лаборатории, без обращения к моделям.

```sh
IDS=1,2,3,7,9,10,11,12,13,14,15,17,18,20,25,26,27,28,29,30,31,35
pnpm eval --case "$IDS" --variant current,none,previous --baseline "$SHORT_DIR" --runs 2 --dry-run
python3 -B "$B/replay.py" writer run41 "$D/four"
python3 -B "$B/replay.py" fact rep4a "$D/four-f"
python3 -B "$B/replay.py" jury rep4a "$D/four-j"
python3 -B "$B/unstable.py" "$D" > "$D/unstable.txt"
cmp "$B/unstable.csv" "$D/unstable.csv"
cmp "$B/unstable.txt" "$D/unstable.txt"
```

План по 44 ответа на условие. Для запланированных 132 генераций использованы пакеты run41–run43 и run51–run53, прямой и обратный порядок. Метки создавались так же, как в первых двух дополнительных повторах, по возрастанию выбранных ID. Судьи получали rep4a, rep4b, rep5a, rep5b, по одиннадцать троек. [Дополнительные решения](unstable.csv) и [счёт](unstable.txt) относятся только к спорному подмножеству. Для планирования живого повтора добавьте --grade, тогда до повторных попыток будет 264 вызова. Систематическую ошибку при полном согласии этот приём не обнаружит.
