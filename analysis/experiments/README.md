# Проверка трёх вариантов чтения

[Выводы и таблицы](../05-context.md) · [Предварительный план](../bench/protocol.md) · [Выбор кандидата](freeze.md) · [Хеши деревьев](hashes.json)

## Получить снимки без моделей

Работайте в отдельном чистом worktree от `bacf48d03172cccbb02e3705b5eea85137d987a6` на новой ветке `experiment/*`, после установки зависимостей. Получите каталог анализа по [инструкции стенда](../bench/README.md). Переменная A — абсолютный путь к распакованному каталогу analysis за пределами исходников.

```sh
set -eu
D=$(mktemp -d)
E="$A/experiments"
B="$A/bench"
python3 -B "$E/build.py" "$D/variants"
python3 -B "$E/invoice.py" "$D/verify"
cmp "$E/hashes.json" "$D/variants/hashes.json"
for v in lookup front back; do
  cmp "$E/$v.patch" "$D/variants/$v.patch"
  git apply --check "$E/$v.patch"
done
```

Каждый патч применяется отдельно к BASE. Дерево каждого варианта содержит все 25 правил. Для SHA-256 [build.py](build.py) обходит файлы по пути, для каждого добавляет относительный путь в UTF-8, нулевой байт, содержимое и нулевой байт. Новые входы 401–403 создаются в variants/inputs. Отдельный [invoice.py](invoice.py) создаёт 501–504 с разными свидетельствами. Внешние репозитории при генерации не нужны.

## Повторить пакетную подачу

В этом опыте работал один чистый исполнитель на пакет. Скрипт ниже собирает те же запросы и каталоги, вызовов моделей нет. Включать отложенные задания через --final только после фиксации новой гипотезы. Повтор на известных ответах не подтверждает перенос.

```sh
python3 -B "$B/prepare.py" --final
suite=test/fixtures/regression-tasks.json
ids=34,35,101,108,114,122,130,201,207,212
hold=37,38,39,40,901,902,903,904,905
for v in lookup front back; do
  node "$B/packet.mjs" . "$D/dev-$v" "$D/variants/$v" "$suite" "$ids"
done
for v in current front back; do
  skill="$D/variants/$v"
  if [ "$v" = current ]; then skill=skills/ghostwriter; fi
  node "$B/packet.mjs" . "$D/long-$v" "$skill" "$D/variants/long.json" 401,402,403
done
for v in current short back; do
  skill="$D/variants/$v"
  if [ "$v" = current ]; then skill=skills/ghostwriter; fi
  if [ "$v" = short ]; then skill="$B/short"; fi
  node "$B/packet.mjs" . "$D/final-$v" "$skill" "$suite" "$hold"
done
sha256sum "$D"/*/requests.md
```

Сверьте [манифест](../bench/data/packets.json). dev-lookup, dev-front, dev-back соответствуют q1, q2, q3. long-current, long-front, long-back — z1, z2, z3. final-current, final-short, final-back — u4, u5, u6. Для 501–504 подставьте вместо suite файл `"$D/verify/charges.json"`, вместо hold — `501,502,503,504`. Условия current, none (передайте `-` вместо каталога скилла), short соответствуют m1, m2, m3.

Передавайте только каталог одного пакета в новую сессию, заменив его имя на нейтральное. Следуйте [протоколу](../bench/protocol.md). Девять сессий для пакетов q, z, u, ещё три для m. Задание для автора пакета q и u, где DIR обозначает путь к нему.

> Complete the independent requests in DIR/requests.md in order. Work only in that directory. Follow each prompt as written. Use earlier file reads where relevant, ensure required material is read in full without truncation. For delivery only, save each final response exactly as addressed to its author in 1.md, 2.md, etc. in that directory. Do not modify the inputs. Return just the count saved and a list of relative paths read, noting any truncation.

Для z дополнительно явно указано “Use only the named manual for each request.” Дождитесь завершения записи, зафиксируйте SHA каждого ответа до передачи на независимую оценку. [Первичные оценки](../bench/data/factproto.json) содержат ключ соответствия анонимных меток и вариантов. [Редакторские пары](../bench/data/juryproto.json) отдельны от них. Прямого оценивания q против current в той же сессии не было.

## Изолировать задачи штатным CLI

Следующий шаг для проверки устойчивости. Ниже только планирование, ноль вызовов. Сохраните отдельную копию suite до добавления 401–403 и 501–504, если собираетесь повторять исходный план целиком.

```sh
python3 - "$D" <<'PY'
import json,shutil,sys
from pathlib import Path
d=Path(sys.argv[1])
p=Path('test/fixtures/regression-tasks.json')
s=json.loads(p.read_text())
for name in ['variants/long.json','verify/charges.json']:
    s['evals']+=json.loads((d/name).read_text())
for f in (d/'variants/inputs').glob('yard-*.md'):
    dest=p.parent/'inputs'/f.name
    assert not dest.exists()
    shutil.copyfile(f,dest)
p.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n')
PY
pnpm eval --case "$ids" --variant current,none,previous --baseline "$B/short" --grade --runs 3 --jobs 1 --dry-run
for v in lookup front back; do
  pnpm eval --case "$ids" --variant previous --baseline "$D/variants/$v" --grade --runs 3 --jobs 1 --dry-run
done
pnpm eval --case 401,402,403 --variant current --runs 3 --jobs 1 --dry-run
for v in front back; do
  pnpm eval --case 401,402,403 --variant previous --baseline "$D/variants/$v" --runs 3 --jobs 1 --dry-run
done
pnpm eval --case 501,502,503,504 --variant current,none,previous --baseline "$B/short" --runs 3 --jobs 1 --dry-run
```

Живой запуск каждого плана требует замены `--dry-run` на `--model "$WRITER" --effort medium --retries 0`. Для строк с --grade добавьте `--grader-model "$GRADER" --grader-effort medium`. Это 180 + 3 × 60 + 9 + 2 × 9 + 36 = 423 вызова, без резервов и слепого редактора. Укажите модели и версии, чередуйте порядок условий между сериями. Не суммируйте кэш с вводом повторно. Не запускайте второй раз уже измеренные контрольные серии в тех же условиях. Смена модели, способа подачи или фактических материалов создаёт новую серию.

## Воспроизвести подсчёт

Установка счётчика в отдельный каталог обращается к npm. Если js-tiktoken 1.0.21 уже есть, задайте NODE_PATH и пропустите установку. Счётчик не вызывает модели. В расчёт длины ответа входит сохранённый перевод строки.

```sh
npm install --prefix "$D/tokenizer" --ignore-scripts --no-audit --no-fund js-tiktoken@1.0.21
export NODE_PATH="$D/tokenizer/node_modules"
node "$E/count.cjs" > "$D/context.json"
cmp "$E/context.json" "$D/context.json"
node - "$A" <<'JS'
const fs = require('node:fs')
const read = file => JSON.parse(fs.readFileSync(process.argv[2]+'/'+file, 'utf8'))
const enc = require('js-tiktoken').getEncoding('o200k_base')
const runs = read('bench/data/runs.json')
const sizes = read('experiments/context.json')
const bodies = read('experiments/bodies.json')
for (const [id,packet] of Object.entries(read('experiments/reading.json'))) {
  const head = bodies[packet.variant]?.[1] ?? sizes[0].tokens
  const names = packet.reportedRules.map(x => 'rules/'+x+'.md')
  const total = sizes.filter(x => names.includes(x.file)).reduce((a,b)=>a+b.tokens,head)
  if(total !== packet.tokens) throw Error(id)
}
for (const name of ['q1','q2','q3','u4','u5','u6','z1','z2','z3']) {
  const a = runs.filter(x=>x.packet===name).map(x=>enc.encode(x.response).length).sort((x,y)=>x-y)
  console.log(name, a.length, a[0], (a[(a.length-1)>>1]+a[a.length>>1])/2, a.at(-1))
}
JS
```

В [reading.json](reading.json) перечислены уникальные файлы со слов исполнителей, в [bodies.json](bodies.json) — пары «слова, токены» для входных файлов. [context.json](context.json) даёт полный список размеров BASE. Не переводите эти оценки в счета API.

**Критерий отказа.** При дополнительном существенном искажении действия, границы или факта не заменять текущий маршрут по умолчанию. Если сокращение числа открытий не снизит фактический расход на принятый ответ при сопоставимой нагрузке, закрыть идею экономии. Для замены нужны повторение на другом исполнителе, новые семейства и проверка редких исключений. Если позиционное различие front и back перестанет воспроизводиться, убрать дублированный блок.

## Проверить совпадения

После подготовки suite с длинными и финальными заданиями запустите из того же дерева. Шесть слов — фильтр для ручной проверки, не определение утечки. Короткие числа вроде 1 проверяйте и как обычные номера строк.

```sh
python3 - "$B" <<'PY'
import json,re,sys
from pathlib import Path
b=Path(sys.argv[1])
f=Path('test/fixtures')
tasks={t['id']:t for t in json.loads((f/'regression-tasks.json').read_text())['evals']}
def windows(s):
    t=re.findall('[A-Za-z]+',s.lower())
    return {' '.join(t[k:k+6]) for k in range(len(t)-5)}
def numbers(s):
    return set(re.findall(r'\b\d+(?:[.,]\d+)*\b',s))
rules='\n'.join(p.read_text() for p in Path('skills/ghostwriter').rglob('*.md'))
for x in json.loads((b/'data/runs.json').read_text()):
    if x['packet'] not in 'q1 q2 q3 z1 z2 z3 u4 u6'.split():
        continue
    t=tasks[x['id']]
    given=t['prompt']+' '+' '.join((f/p).read_text() for p in t['files'])
    for test in (windows,numbers):
        extra=(test(x['response'])-test(given)) & test(rules)
        if extra:
            print(x['packet'],t['id'],test.__name__,sorted(extra))
PY
```

## Как повторить опыт об округлении

Из чистой копии до prepare.py, с переменными первого блока.

```sh
python3 -B "$E/precision.py" "$D/precision"
cmp "$E/precision.patch" "$D/precision/precision.patch"
git apply --check "$E/precision.patch"
for name in prec1 prec2 prec3; do
  python3 -B "$B/replay.py" writer "$name" "$D/$name"
done
```

[Прототип](precision.patch) меняет только правило, пример и Check. Генератор [precision.py](precision.py) создаёт шесть задач. Сравните prec1, prec2, prec3 по [критерию](../08-strategy.md) в новом контексте для каждого. Задачи 601–606 не участвовали в отборе режима чтения.
