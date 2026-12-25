# EarthNG Plus — рабочее состояние

## Изменения, ожидающие проверки в BeamNG

- Детализация деревьев по скорости выключена по умолчанию: `lodSpeed=false`. Включение настройки `Model detail by speed` снова разрешает снижать `$pref::TS::detailAdjust` на скорости ради FPS.
- Упреждение запроса near-сцен по маршруту увеличено с 24 до 30 секунд, чтобы полноценные деревья и прочая сцена запрашивались раньше.
- Это меняет только поведение стриминга/детализации: количество деревьев, их размещение и геометрия не менялись. Нужен заезд на 180 км/ч с проверкой времени появления деревьев, FPS и пиков frame time.

Build 0.081: `generator.lua` восстановлен из сохранённого снимка `stable/0.2` (Build 0.034) для повторной проверки зданий в Верхнем Уфалее. Build markers синхронизированы на `0.081`; ветка `stable/0.2` не изменялась. Runtime-проверка в BeamNG ожидается.


Build 0.079: сохранена защита от проваливания при стриминге грунта из 0.077; мостовой проход остаётся отключённым. Исправлен резервный путь создания деревьев: если ForestItem не создаётся и дерево переходит в TSStatic, ему явно назначается `collisionType = None`. Коллизии остальных объектов не меняются. Маркеры синхронизированы на 0.079; требуется проверка в BeamNG.

Build 0.078: для отдельного A/B-теста сохранена новая защита от проваливания при стриминге грунта из 0.077; мостовой проход из 0.076 временно убран. Поведение мостов возвращено к состоянию до 0.076. Исправлен отдельный HUD номера билда: теперь он получает собственное событие раз в секунду и не зависит от видимости диагностики травы. Маркеры синхронизированы на 0.078. Проверка FPS и физики в BeamNG ожидается.

Build 0.077: перенесена защита от проваливания при стриминге грунта. Если TerrainBlock ещё обрабатывает патч, участок с машиной и участки впереди неё в пределах скоростного упреждения собираются параллельно и добавляются в текущий патч. Уже записанные, но ещё не включённые в физическую коллизию чанки отслеживаются; коллизия перестраивается до приближения машины к такому чанку. После перестройки отслеживание сбрасывается. Существующая проверка тоннелей по manifest-volume сохранена. Специальная upstream-коррекция глубины net для shared-rule stone не переносилась: в этой ветке другая модель рельефа и нет соответствующего shared-rule пути. Пулы растительности не менялись. Маркеры синхронизированы на 0.077; нужна проверка в BeamNG.

Build 0.076: перенесён проход из 1.4.2, который прижимает Terrain под нижней плоскостью пролёта моста по всей ширине, чтобы грунт не проступал сквозь дорожное полотно. Тоннельная логика восстановления и явная проверка tunnel-volume сохранены. Отдельная защита от проваливания при высокоскоростном стриминге грунта в 0.076 не добавлялась, она перенесена в 0.077. Модели и пулы спавна не менялись. Маркеры версии синхронизированы на 0.076; нужна проверка в BeamNG.

Build 0.075: восстановлены восемь путей сухостоя beech/oak, удалённых в 0.074 (East Coast USA и shared library). Удаление сухостоя Douglas fir из Build 0.072 сохранено. Другие пулы, живые деревья, каталоги материалов и правила спавна не менялись. Все маркеры синхронизированы на 0.075; проверка в BeamNG ожидается.

Build 0.074: из пула спавна удалены все восемь путей сухостоя beech/oak из East Coast USA и общей библиотеки. Остальной сухостой, включая тропические ветви, можжевельник, снежные ветки и сухие кусты, сохранён. Живые деревья beech/oak и каталоги материалов не затронуты. Визуальный результат проверяется в BeamNG. Все маркеры синхронизированы на 0.074.

Build 0.073: для моделей деревьев East Coast USA добавлен родительский каталог `/levels/east_coast_usa/art/shapes/trees/main.materials.json`. Он загружается вместе с семейным `main.materials.json` и `common/main.materials.json` для локальных моделей бука и дуба. Пулы растительности, виды, плотность, размещение и геометрия не менялись. Визуальный результат требует проверки в BeamNG. Все маркеры синхронизированы на 0.073.

Build 0.072: из пула сухостоя удалены восемь путей моделей Douglas fir (dead branches, dead, dead_02, chopped across East Coast USA and Snowy Mountain). Сухостой бука, дуба и других семейств сохранён; живые Douglas fir и их каталоги материалов не затронуты. Маркеры синхронизированы на 0.072. Визуальный результат удаления проверяется в BeamNG.

Build 0.071: для моделей сухостоя Douglas fir зарегистрирован собственный `trees_douglasfir/main.materials.json`. Теперь перед появлением модели загружаются и материалы её семейства, и общий `common/main.materials.json` с определениями срезов и щепы. Пулы растительности, выбор видов, плотность, размещение и геометрия не менялись. Визуальный результат требует проверки в BeamNG. Все маркеры синхронизированы на 0.071.

Build 0.070: упавшие деревья, брёвна и мёртвые ветви теперь проверяются по габариту выбранной модели с учётом масштаба. Для Flora Pack используется размер выбранной модели; для штатного fallback применяются консервативные размеры семейств моделей (по умолчанию 20 м). Проверка выполняется круговой огибающей, не зависящей от поворота модели, относительно существующего индекса дорожных сегментов и сохраняет запас 10 м от края дороги. Пулы растительности, плотность, шаг scatter и точки спавна не менялись. Визуальный результат требует проверки в BeamNG. Все маркеры синхронизированы на 0.070.

Build 0.069: исправлена загрузка материалов для общей библиотеки растительности BeamNG. Для beech и oak зарегистрированы East Coast main manifests и общий каталог деревьев; `VEG.stockFor()` теперь обрабатывает `/assets/meshes/foliage/trees_library/`, а не только `/levels/`. Пулы моделей, селекторы, плотность, размещение и геометрия не менялись. Статические проверки выполнены, визуальный рендер требует проверки в BeamNG. Все маркеры синхронизированы на 0.069.

Build 0.068: в существующие наборы добавлены шесть проверенных Phase 2 моделей из общей библиотеки BeamNG: один дубовый куст, две формы мёртвой дубовой древесины, две лесные кроны дуба и одна крупная крона. Используются уже загружаемые материалы East Coast oak. Климатические селекторы, VFS-фильтр, плотность, масштаб и правила размещения не менялись. Визуальный рендер материалов требует проверки в игре. Все маркеры синхронизированы на 0.068.

Build 0.067: в существующие наборы добавлены шесть проверенных Phase 2 моделей из общей библиотеки BeamNG: две буковые лесные кроны, две крупные буковые кроны и два варианта дубового кустарника. Используются уже загружаемые материалы East Coast beech/oak. Климатические селекторы, VFS-фильтр, плотность, масштаб и правила размещения не менялись. Визуальный рендер материалов требует проверки в игре. Все маркеры синхронизированы на 0.067.

Build 0.066: в существующие наборы добавлены шесть проверенных Phase 2 моделей из общей библиотеки BeamNG: четыре варианта буковых кустов и две формы буковой мёртвой древесины. Используются уже загружаемые материалы East Coast beech. Климатические селекторы, VFS-фильтр, плотность, масштаб и правила размещения не менялись. Визуальный рендер материалов требует проверки в игре. Все маркеры синхронизированы на 0.066.

Build 0.065: в существующие наборы добавлены шесть штатных моделей, прошедших Phase 2: кипарис West Coast, две кроны cork oak Snowy Mountain и три формы мёртвой древесины Douglas-fir Snowy Mountain (сухое дерево, ветви и срубленный ствол). Зарегистрирован существующий Snowy cork-oak material manifest: JSON успешно разбирается, но разрешение текстур и визуальный рендер требуют проверки в игре. Климатические селекторы, VFS-фильтр, плотность, масштаб и правила размещения не менялись. Все маркеры синхронизированы на 0.065.

Build 0.064: в существующие наборы добавлены шесть штатных моделей, прошедших Phase 2: три варианта крон тополя Snowy Mountain, две малые формы Douglas-fir и сухая ветвь можжевельника Utah. Материалы Snowy poplar, Douglas-fir и Utah juniper уже зарегистрированы. Климатические селекторы, VFS-фильтр, плотность, масштаб и правила размещения не менялись. Визуальная пригодность требует проверки в BeamNG. Все маркеры синхронизированы на 0.064.

Build 0.063: в существующие наборы добавлены семь штатных моделей, прошедших Phase 2: три кустовые формы осины Snowy Mountain, shrub_g Snowy Mountain, две малые кроны осины Snowy Mountain и вторая форма Spanish bayonet West Coast USA в набор кустарников жарких пустынь. Используются уже зарегистрированные birch/shrub manifests и общие материалы уровня. Климатические селекторы, VFS-фильтр, плотность, масштаб и правила размещения не менялись. Визуальная пригодность требует проверки в BeamNG. Все маркеры синхронизированы на 0.063.

Build 0.062: в существующие горные наборы добавлены восемь штатных моделей Douglas-fir из Snowy Mountain: четыре крупные кроны, две малые и две карликовые кустовые формы. Материалы папок Douglas-fir и shrub уже зарегистрированы. Климатические селекторы, VFS-фильтр, плотность и правила размещения не менялись. Визуальный масштаб требует проверки в BeamNG. Все маркеры синхронизированы на 0.062.

Build 0.061: в существующий набор крон смешанного леса добавлены шесть штатных вариантов осины Snowy Mountain: две лесные формы, две крупные и две малые кроны. Manifest папки birch уже зарегистрирован загрузчиком штатной растительности. Климатический выбор, VFS-фильтр, плотность и правила размещения не менялись. Визуальный масштаб требует проверки в BeamNG. Все маркеры синхронизированы на 0.061.

Build 0.060: добавлены четыре штатные формы lush ferns Snowy Mountain в набор подлеска бореальных лесов и две формы dry plant в существующий набор сухого groundcover. Используется уже зарегистрированный Snowy Mountain groundcover manifest; климатические селекторы, VFS-фильтр, плотность и правила размещения не менялись. Визуальный масштаб требует проверки в BeamNG. Все маркеры сборки синхронизированы на 0.060.

Build 0.059: добавлены шесть новых штатных моделей в существующие региональные пулы: высокая секвойя и групповая форма эвкалипта West Coast USA; высокий городской дуб, две формы scraggly и tall_plant из Italy. Для моделей используются уже подключённые level material manifests. Существующие климатические селекторы, VFS-фильтр, плотность, масштаб и правила scatter не менялись. Визуальный масштаб и пригодность требуют проверки в BeamNG. Маркеры release_info.lua, install.py и Performance Monitor синхронизированы на 0.059.

Build 0.035: расширен штатный stock-groundcover без копирования игровых моделей в мод. Для boreal forest-floor scatter добавлены две модели bilberry из Snowy Mountain; в stock deadwood fallback добавлены два dead-bush и два fir-dead-branches варианта из того же уровня. В пустынный groundcover Johnson Valley добавлены недостающие варианты dry bush 02/04 и dry plant 03. Новые пути проходят через существующий `VEG.have` VFS-фильтр; для Snowy Mountain groundcover подключён `main.materials.json`. Региональные tree palettes, плотность, геометрия, водные/дорожные исключения не менялись. Build ID синхронизирован на `0.035` в `release_info.lua`, `install.py` и Performance Monitor. Нужна проверка наличия моделей и внешнего вида в BeamNG.

# EarthNG Plus — рабочее состояние

Build 0.034: боковые скаты грунтовых/гравийных дорог (grade 2–4) получили отдельный материал `road_verge_dirt` на штатных PBR-картах `dirt_crumbly`, с нейтральным коричнево-серым tint и повтором текстуры 4.0 м. Материал применяется только к обочинам graded roads; paved-road verges и overgrown grade-5 roads сохраняют прежний вид. Центральная грязевая накладка, её масштаб 3.2 м, геометрия и физика не менялись. Fast-art путь переведён на v14, установщик переносит v13 и более старые пакеты. Визуальный результат требует проверки в BeamNG.
Текущий development build ID: `0.034`; маркеры синхронизированы в `release_info.lua`, `install.py` и Performance Monitor.

Build 0.033: исправлена ширина полевой грязевой накладки: decal больше не выходит за пределы верхней части колеи на боковые скаты (DECAL.rutsWide = 1.0). Маска краёв сужена внутрь ширины полотна. Масштаб Brown Mud 03 увеличен с 1.3 до 3.2 м на повтор по обеим UV-осям. Диффузная карта смягчена смешиванием с Gaussian blur (30%) и снижением насыщенности до 82%, чтобы коричневые puddle-пятна не читались как отдельные водяные колеи. Геометрия профиля, центральный просвет, высота декаля и физика DIRT сохранены. Fast-art путь мигрирован на v13; установщик переносит v12 и более старые ресурсы, добавляет обновлённые карты в ZIP. Runtime-визуализация требует проверки в BeamNG.
Текущий development build ID: `0.033`; маркеры синхронизированы в `release_info.lua`, `install.py` и Performance Monitor.

Build 0.032: первый вариант Brown Mud 03 был проверен пользователем; накладка перекрывала боковые скаты, масштаб был слишком мелким, а puddle-пятна слишком контрастными. Исправления внесены в Build 0.033.

Build 0.030: сохранено исключение штатного GroundCover на пешеходных покрытиях. Диагностика работает только при открытом Grass Debug HUD и с частотой 1 Гц; счётчики читаются через `VariableRegistry.get` без устаревшего fallback. Worker VM использует явную регистрацию общего глобального entry point, а EarthNG extensions получают manual unload mode до загрузки. FPS и оставшиеся C++ ошибки материалов/PNG требуют повторной проверки в игре.
Build 0.029: pedestrian-path masking is restricted to the stock GroundCover TerrainBlock. All custom vegetation checks have been removed from this mask, and its spatial index is built only for near tiles with `groundBlock` enabled. This avoids unrelated generator work; FPS impact still requires in-game measurement.
Build 0.028: GroundCover diagnostics use `variableRegistry.get` instead of deprecated `getConsoleVariable`.
Build 0.027: пользователь подтвердил в игре, что штатная жёлтая трава Ground Cover больше не появляется на пешеходных дорожках и тротуарах. Автоматические тесты `test_generator.py` (189) и `test_turf.py` (31) прошли. Build 0.027 заменён новым Build 0.028 только для исправления устаревшего диагностического API.
- Реализован первый runtime/UI слой: отдельное Lua extension и HUD app.
- Сэмплируется GE onUpdate dtReal; метрика обозначена как game-loop frame time, не GPU frame time.
- Записываются average FPS, 1% low, P50/P95/P99, max frame time, stutters >33.3/50/100 ms, 0.25 s time series и Lua heap samples.
- Результат сохраняется отдельным timestamped JSON; имя файла не перезаписывается.
- Режимы warm/cold, маршрут, повтор и окружение вводятся в HUD вручную.
- UI app устанавливается через install.py; runtime extension загружается из e2r/world.lua.
- Исправлен путь Lua extension: BeamNG разрешает `e2r_performance_monitor` как `lua/ge/extensions/e2r/performance/monitor.lua`; manual unload mode зарегистрирован в `scripts/earth2road_world/modScript.lua` до загрузки EarthNG. Исправление внесено в development, ожидает повторной проверки в игре.
- Пока не проверено в самой игре: фактический frame delta, корректность сохранения JSON через штатные API BeamNG и overhead.
- Не заявлять GPU time, CPU/GPU utilization, system RAM или автоматическое считывание версии/машины/графики. Эти поля пока ручные или отсутствуют.
Build 0.004: добавлен перебор пользовательского и резервных каталогов сохранения JSON. Runtime-проверка показала, что создание каталога всё ещё не работает.
Build 0.005: сохранение через `FS:getUserPath()` в `EarthNG_Performance_Logs` не сработало на компьютере пользователя.
Build 0.006: попытка писать через `io.open` в абсолютный путь Documents завершилась ошибкой открытия файла.
Build 0.007: запись переведена на штатные API BeamNG `FS:directoryCreate` + `jsonWriteFile`, по тому же шаблону, который уже используется в `e2r/editstore.lua` для сохранения пользовательских данных. Путь относительно user folder: `settings/earthng/performance/`. После записи проверяются `FS:fileExists` и `FS:fileSize`. Runtime-проверка в игре всё ещё необходима.
Build 0.008: `onUpdate` немедленно выходит, если запись не активна; frame sampling, накопление статистики, сортировки и публикация выполняются только во время записи. В HUD добавлена кнопка сворачивания до компактной строки заголовка.
Build 0.009: если PNG-тайл офлайн-карты не загружается, `planetMap.lua` помечает его повреждённым и загружает более грубый родительский тайл вместо пустого участка; повреждённый файл не пробуется каждый кадр. Установщик проверяет сигнатуру PNG, SHA-1-префикс имени и декодирование каждого уникального тайла, выводя предупреждение и список проблем. Runtime-проверка восстановления карты в BeamNG ещё не выполнена.
Build 0.015: глубокая вода исключается из тоннельного коридора, но над ним остаётся тонкий слой поверхности. Статические city3d-здания над тоннелем заменяются стандартной геометрией с поддержкой вырезания; нижняя граница вырезания расширена на 1.5 м. Требуется проверка в BeamNG.
Следующий шаг: проверить исправления Build 0.016 тестами `test_generator.py` и `test_shore.py`, затем остальными целевыми модулями. До прохождения проверок не устанавливать сборку. После статической проверки выполнить runtime-тест подводных тоннелей, фундаментов, пересечений и входов/выходов.
## Ветки и база
- `development` — основная рабочая ветка; документация ведётся только здесь.
- `stable/0.2` — кодовая база, от которой начата текущая development-линия.
- `stable/0.1` — предыдущий зафиксированный snapshot.
- `experiment/0.1` — сохранённый прежний development, HEAD `3710d8562765355664fd3e6d5bd83294fc4d9531`.
- На момент подготовки заметки `development` и `stable/0.2` указывали на один commit; после добавления этих docs development закономерно получит отдельные commits.
Не делать force-reset stable-веток. Не писать в `master` без прямого разрешения.
## Текущая техническая база
- Основная игровая реализация: `mod/lua/ge/extensions/e2r/`.
- Генерация растительности и выбор моделей: в первую очередь `generator.lua`, `flora.lua`, `biome.lua`, `turf.lua`; проверять реальные вызовы и потоки перед изменением.
- `turf.lua` реализует engine GroundCover на скрытом TerrainBlock, с локальными patch/updateGrid механизмами и климатическими наборами.
- `flora.lua` отвечает за видовую/региональную растительность и интеграцию optional flora pack.
- `generator.lua` также создаёт растительность основного генератора. Не считать, что все деревья/кусты проходят через `flora.lua`.
- В репозитории есть инвентаризация BeamNG assets: `BeamNG_Vegetation_Asset_DB/` и скрипты сканирования/валидации. Проверить актуальность датасета перед выводами.
- Существующие исследования растительности находятся в `docs/vegetation/`; использовать как исходные материалы, но проверять их выводы по текущему коду и данным.
## Важные наблюдения / ограничения
- Нельзя утверждать, что модель отсутствует в моде, только потому что её нет в одном наборе: проверить все генераторы, climate sets, fallback и optional packs.
- Для каждого кандидата различать: asset есть в установке BeamNG; asset валиден/имеет зависимости; asset доступен через VFS; asset уже используется где-либо в EarthNG; asset реально выбирается в runtime.
- Новые виды должны подбираться по месту обитания/климату/биому, а не добавляться одним глобальным списком.
- Для Амазонии отдельно учитывать слои леса: canopy/emergent, understory, palms, tree ferns, bamboo/lianas, shrubs, ground plants, wetlands/riparian vegetation. Не считать этот список утверждённым составом до сверки с доступными моделями.
- Не менять одновременно селекторы видов, географический resolver и runtime spawning без необходимости.
- Пользователь не хочет лишних тестов/диагностик. Не запускать тяжёлые тесты и не предлагать повторять уже закрытые проверки без конкретной причины.
- Проблема позднего LOD деревьев исчезла после чистой переустановки Windows; точная причина не установлена. Не возвращаться к этой диагностике без нового проявления.
## Следующий план
1. Прочитать текущие `generator.lua`, `flora.lua`, `biome.lua`, `turf.lua` и связанные таблицы наборов.
2. Сопоставить текущие модели/виды с инвентаризацией BeamNG assets. Получить список доступных, но не используемых моделей.
3. Разделить кандидатов на деревья, кустарники, травы/цветы, папоротники, водные/болотные растения и прочие ground-cover виды.
4. Для каждого кандидата записать asset path, зависимости/materials, LOD/формат, климат/биом и предполагаемый слой.
5. Составить компактную матрицу регионов/сообществ, начиная с Амазонии и других крупных недостающих биомов.
6. Реализовать небольшими этапами: сначала корректная доступность/выбор ограниченного набора, затем расширение сообществ и регионов.
7. После каждого этапа обновить этот файл и CHANGELOG. Фактический runtime-статус помечать отдельно.
## Правила ведения этой памяти
- **Обязательное правило build-версии:** любое изменение кода/ресурсов/конфигурации в `development`, которое пользователь должен получить через `git pull`, установить и запустить в BeamNG, требует увеличения build ID на `0.001`, даже если изменение крошечное или состоит из одной строки. Следующая версия после `0.017` — `0.018`. Один комплект изменений, выдаваемый пользователю для одной установки, получает один новый номер; не увеличивать номер отдельно за каждый файл внутри этого комплекта.
- При каждом таком обновлении синхронно менять `mod/lua/ge/extensions/e2r/release_info.lua` (version и build), `install.py` (`EXPECTED_BUILD_ID`), а также все runtime/UI/JSON места, которые показывают или записывают build ID. Проверить поиском по репозиторию, что старый ID не остался в активных маркерах. Добавить запись в `CHANGELOG.md` и указать новый ID здесь.
- Не просить пользователя устанавливать runtime-изменения, пока маркер не увеличен и установщик не проверяет новый ID. Документационные правки, которые не требуют установки/запуска игры, сами по себе номер не увеличивают.
- Это handoff для следующего чата, не пользовательская документация.
- Обновлять после существенного изменения кода/архитектуры/решения, не после каждой мелочи.
- Всегда указывать точные пути, функции, commit/build IDs, что проверено и что осталось.
- Разделять факты, гипотезы и планы. Не объявлять задачу завершённой без подтверждения.
- Перед окончанием чата обновить Current task, Completed, Known issues и Next steps.
Build 0.030 includes the Build 0.029 field-track material update using BeamNG Dirt_road_variation_02. The material change and Build 0.030 diagnostics are both retained in development.


## Build 0.036 · Alpine rock variety
`development` now includes a guarded expansion of `VEG.mountainRocks` using selected Snowy Mountain rock models. The existing alpine/tundra selector and scatter limits are unchanged; desert sets are untouched. Runtime marker is 0.036. The registry confirms the model paths and metadata referrers, but not actual VFS availability or rendered appearance. User in-game validation remains required.


## Build 0.037 · Forest deadwood variety
`development` now includes three additional East Coast USA dead-tree variants in the existing deadwood fallback pool. The scatter policy and road clearance are unchanged. Runtime marker is 0.037; user in-game validation remains pending.


## Build 0.038 · Tropical understory
`development` now includes two additional tiny Jungle Rock Island shrub models in the existing tropical bush set. The rainforest/savanna selector, VFS filtering, spawn policy and geometry are unchanged. Runtime marker is 0.038; user in-game validation remains pending.


## Build 0.039 · Tropical canopy
`development` now includes three additional Jungle Rock Island tropical tree variants in the existing tropical canopy set. The biome selector, VFS filtering, spawn policy and geometry are unchanged. Runtime marker is 0.039; user in-game validation remains pending.


## Build 0.040 · Coconut palm variety
`development` now includes the tiny and bent Jungle Rock Island coconut palm variants in the existing palm set. Climate selection, VFS filtering, spawn policy and geometry are unchanged. Runtime marker is 0.040; in-game validation remains pending.


## Build 0.041 · Tropical broadleaf understory
`development` now includes three additional Jungle Rock Island wide-leaf variants in the existing tropical bush set. Climate selection, VFS filtering, spawn policy and geometry are unchanged. Runtime marker is 0.041; in-game validation remains pending.


## Build 0.042 · Tropical wide-leaf variety
`development` now includes four additional Jungle Rock Island tropical plant 03 variants in the existing tropical bush set. Climate selection, VFS filtering, spawn policy and geometry are unchanged. Runtime marker is 0.042; in-game validation remains pending.


## Build 0.043 · Snowy Mountain Douglas fir
`development` now includes four tall Douglas fir variants from Snowy Mountain in the existing fir set. Species selection, VFS filtering, spawn policy and geometry are unchanged. Runtime marker is 0.043; in-game validation remains pending.


## Build 0.044 · Temperate forest understory
`development` now includes additional East Coast USA beech, aspen and oak shrub forms in the existing forest-understory pool. The current scatter path and availability filtering are unchanged. Runtime marker is 0.044; in-game validation remains pending.


## Build 0.045 · Utah arid groundcover
`development` now includes three Utah dry-plant groundcover models in the existing arid vegetation pool. Climate selection, VFS filtering and scatter policy are unchanged. Runtime marker is 0.045; in-game validation remains pending.


## Build 0.046 · Snowy Mountain deadwood
`development` now includes one Snowy Mountain dead Douglas fir model in the existing forest deadwood pool. The stock material resolver, VFS filter, scatter policy and road-clearance rules are unchanged. Runtime marker is 0.046; in-game validation remains pending.


## Build 0.047 · Desert shrub variety
`development` now includes the Johnson Valley tiny desert bush in the dry and hot desert shrub pools. Climate selection, VFS filtering and scatter policy are unchanged. Runtime marker is 0.047; in-game validation remains pending.


## Build 0.048 · Tundra shrub variety
`development` now includes the second East Coast USA Douglas fir bush variant in the existing tundra/alpine shrub pool. The climate selector, material dependencies, VFS filtering and scatter policy are unchanged. Runtime marker is 0.048; in-game validation remains pending.


## Build 0.049 · Tropical canopy size range
`development` now includes the tiny Jungle Rock Island tropical tree variant in the existing canopy pool. Climate selection, material resolution, VFS filtering and scatter policy are unchanged. Runtime marker is 0.049; in-game validation remains pending.


## Build 0.050 · Aspen canopy expansion
`development` adds six East Coast USA aspen tree models to the existing temperate forest pool. Registry Phase 2 status is verified with no geometry warnings. Existing selector, material resolution, VFS filtering and scatter policy are unchanged. Runtime marker 0.050; in-game validation pending.


## Build 0.051 · Beech and oak canopy expansion
`development` adds six East Coast USA beech/oak models to the existing temperate forest pool. Registry Phase 2 status is verified with no geometry warnings. Existing selector, material resolution, VFS filtering and scatter policy are unchanged. Runtime marker 0.051; in-game validation pending.


## Build 0.052 · Utah juniper shrub expansion
`development` adds six Utah juniper models to the existing dry and hot desert shrub pools. Registry Phase 2 status is verified with no geometry warnings. Existing climate selection, material resolution, VFS filtering and scatter policy are unchanged. Runtime marker 0.052; in-game validation pending.


## Build 0.053 · West Coast redwood canopy
`development` adds six registry-verified West Coast redwood canopy variants to the existing `pineWest` selection pool. No new spawn points or density changes; models compete within existing selected tree placements. Runtime marker 0.053. Visual runtime validation remains pending.


## Build 0.054 · Alpine shrub variety
`development` adds six Snowy Mountain shrub variants to `VEG.tundraShrub` and the stock material resolver. They use the existing high-elevation/tundra selection and placement points; density and spacing are unchanged. Runtime marker 0.054. Visual validation pending.


## Build 0.055 · Temperate forest understory
`development` adds seven East Coast USA shrub variants to `BUSHES`, including coastal oak/pine shrub forms and two beech bush forms. Existing understory lattice, density, spacing and availability filtering are unchanged. Runtime marker 0.055; visual validation pending.


## Build 0.056 · Tropical deadwood variety
`development` adds six JRI deadwood models to the existing `VEG.layers.deadwood` fallback set. JRI tree material manifests are already registered. Road-edge clearance, scatter points and density are unchanged. Runtime marker 0.056; visual validation pending.


## Build 0.057 · Dry groundcover variety
`development` adds six Snowy Mountain dry groundcover models to `VEG.desertPlants`. Existing arid selection, scatter density and availability filtering are unchanged; the Snowy Mountain groundcover manifest was already registered. Runtime marker 0.057; visual validation pending.


## Build 0.058 · Mediterranean shrubs and fan palms
`development` adds four Italy shrub variants to `VEG.chaparral` and four fan-palm variants to `VEG.palmFan`. Existing Mediterranean/palm eligibility, material resolver, VFS filtering and scatter policies remain unchanged. Runtime marker 0.058; visual validation pending.
