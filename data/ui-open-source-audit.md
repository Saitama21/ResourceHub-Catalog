# ResourceHub: бесплатный UI-код, Liquid Glass и альтернативы CodeXr

Проверено 2026-12-13. База PR №4: 1 646 ресурсов. Добавлено 13 уникальных записей; Simple Liquid Glass обновлён по существующему URL. Итого 1 659. Проверены дубли на ветке PR №4 и в параллельной ветке `data/enrichment`. Чужой код, изображения, шаблоны и платные пакеты не импортировались. Схема каталога и Graphite не менялись.

## Что означает совместимость

- **React:** применимость исходника, а не возможность открыть сайт. У QODesign Free есть HTML-версия, у Simple Liquid Glass — Web Component. Библиотеки из списка не становятся нативными контролами Windows или macOS.
- **PWA:** кроме Kesai, записи ниже — кандидаты для включения выбранного кода в веб-приложение. Для офлайна собирать код, зависимости, иконки, шрифты и необходимый фон локально; не рассчитывать на CDN, удалённое демо или реестр при запуске. Сам ResourceHub ZIP — статический каталог, не установленная PWA; внешние ссылки офлайн не открываются.
- **Electron и Tauri:** это оценка, а не проверенная сборка. Electron использует [Chromium-рендерер](https://www.electronjs.org/docs/latest/tutorial/process-model); в [Tauri](https://v2.tauri.app/reference/webview-versions/) Windows использует WebView2, macOS — WKWebView. Chromium-эффект потенциально доступен в Electron и Windows WebView2 при нужной версии и доступном GPU; на macOS Tauri ориентироваться на ограничения WebKit. Возможность открыть демо не подтверждает производительность.
- **Safari:** [Tailwind v4](https://tailwindcss.com/docs/compatibility) требует Safari 16.4+, отдельные эффекты могут требовать больше или не работать вообще. Для кастомных бликов и оптики проверять резервный CSS, отключение анимации, потерю WebGL и несколько одновременно видимых компонентов. Физический iPhone, Safari на macOS, Electron, Tauri и установленная PWA с этими библиотеками отдельно не тестировались.
- **Права:** MIT разрешает коммерческое использование и изменение при сохранении уведомлений об авторских правах и лицензии. Изучать исключения для шрифтов, перенесённых компонентов, изображений и Pro-материалов отдельно. Привязка лицензии к ревизии означает именно проверенный исходный код, не все платные продукты автора.
- **Доступность:** GitHub и лицензии проверены по содержимому. В отчёте указаны открывшиеся официальные документы и демо; React Magic UI и Simple Liquid Glass ведут к демо в исходниках, потому что публичный хостинг не удалось подтвердить. Некоторые живые ссылки отдали JS-оболочку, а не доказательство работы каждой интеракции.

## Принятые записи

### OpenGlass UI
Кнопки, вкладки, меню и панели Liquid Glass для React. Базовые материалы на CSS, оптический WebGL-слой включается отдельно.

- [GitHub](https://github.com/moekoelueker/open-glass-ui) · [Лицензия MIT](https://github.com/moekoelueker/open-glass-ui/blob/c5e04fcdd9f3964696ba2ab09f41f10224929006/LICENSE) · [Документация](https://moelueker.com/liquid-glass) · [Демо/витрина](https://moelueker.com/liquid-glass).
- React 18–19. CSS-стекло и непрозрачный резерв; WebGL2 опционален. Базовый Safari заявлен автором, оптику и скорость проверить на целевых устройствах.

### react-magic-ui
Стеклянные кнопки, карточки, вкладки, поля и модальные окна для React без Tailwind. Преломление по краю работает в Chromium, в Safari остаётся размытие.

- [GitHub](https://github.com/tweeedlex/react-magic-ui) · [Лицензия MIT](https://github.com/tweeedlex/react-magic-ui/blob/2756ae5816e9bfa8965d121eb35babeb0e579b6f/LICENSE) · [Документация](https://github.com/tweeedlex/react-magic-ui/blob/2756ae5816e9bfa8965d121eb35babeb0e579b6f/README.md) · [Демо в исходниках](https://github.com/tweeedlex/react-magic-ui/blob/2756ae5816e9bfa8965d121eb35babeb0e579b6f/src/components/glass/__docs__/Glass.stories.tsx).
- React 18–19, CSS, clsx и Inter (OFL); учесть отдельные уведомления Framework7. Хостинг демо не подтвердился, ссылка ведёт к исходнику Storybook.

### Simple Liquid Glass
Компонент стеклянной оптики для React и Web Components. В Safari преломляет явно заданный фон через WebGL; без него доступно матовое CSS-стекло. Pro-эффекты не входят.

- [GitHub](https://github.com/lucaperullo/simple-liquid-glass) · [Лицензия MIT](https://github.com/lucaperullo/simple-liquid-glass/blob/63e19ca447d2ee0748204bb3c3bff71565b491aa/LICENSE) · [Документация](https://github.com/lucaperullo/simple-liquid-glass/blob/63e19ca447d2ee0748204bb3c3bff71565b491aa/docs/frameworks/vanilla.md) · [Демо в исходниках](https://github.com/lucaperullo/simple-liquid-glass/blob/63e19ca447d2ee0748204bb3c3bff71565b491aa/demo/demo.html).
- React 16.8–19 или Web Component. Учесть WebGL, CORS фона и отдельные уведомления. Внешнее демо не подтвердилось, сохранён локальный пример из репозитория.

### Plasma UI
Перетаскиваемые стеклянные панели для React с преломлением и слиянием на WebGL-холсте. Лучше подходят для настольного рабочего пространства, чем для плотного мобильного интерфейса.

- [GitHub](https://github.com/CruxGarden/plasma-ui) · [Лицензия MIT](https://github.com/CruxGarden/plasma-ui/blob/09ecfb73c589634b108802287496139591a5b886/LICENSE) · [Документация](https://github.com/CruxGarden/plasma-ui/blob/09ecfb73c589634b108802287496139591a5b886/README.md) · [Демо/витрина](https://cruxgarden.github.io/plasma-ui/).
- React ≥18, WebGL2 и CSS-резерв. Upstream указывает Safari 16.4+ для WebGL2; реальный FPS и режим без GPU не проверены. Демо открылось как JS-оболочка.

### liquefy-ui
Стеклянные React-компоненты с пружинными анимациями и установкой через реестр shadcn. Преломление живого фона в исходнике ограничено Chromium.

- [GitHub](https://github.com/liquefy-ui/liquefy-ui) · [Лицензия MIT](https://github.com/liquefy-ui/liquefy-ui/blob/ad2689d058a98484f01f1331af54a5cd3fe2e874/LICENSE) · [Документация](https://liquefy-ui.com/llms.txt) · [Демо/витрина](https://liquefy-ui.com/).
- React ≥18.2, Base UI и собственное ядро; обычное стекло и поддерживаемые WebGL-эффекты не равны преломлению фона в Safari. Проверять reduced motion и GPU. Демо открылось как JS-оболочка.

### LiquidGlass (exist08)
React-обёртка для стеклянных карточек и кнопок. Эффект преломления использует SVG-фильтр; для Safari предусмотрен вариант с CSS-размытием.

- [GitHub](https://github.com/exist08/liquid-glass-component) · [Лицензия MIT](https://github.com/exist08/liquid-glass-component/blob/68e805143b69fd57224c79eb80b723d19180e01a/LICENSE) · [Документация](https://github.com/exist08/liquid-glass-component/blob/68e805143b69fd57224c79eb80b723d19180e01a/README.md) · [Демо/витрина](https://exist08.github.io/liquid-glass-component/).
- React ≥18. Настоящее преломление в Safari iOS/macOS не поддерживается по README; в WKWebView рассчитывать на размытие, а не оптику.

### Motion UI (Blacknest)
Бесплатные примеры анимаций и компонентов для React: переходы, панели и стеклянные эффекты. Можно выбирать отдельные реализации, не подключая весь набор.

- [GitHub](https://github.com/Rkj0123/motion-ui-skill) · [Лицензия MIT](https://github.com/Rkj0123/motion-ui-skill/blob/49da72da5d3604c4d6fb829fc6f02cef2810dabb/LICENSE) · [Документация](https://blacknest.dev/motion/docs) · [Демо/витрина](https://blacknest.dev/motion/).
- React/Next, Motion, Tailwind; WebGL2 и дополнительные зависимости выбираются по компоненту. Стеклянный код также сохраняет MIT notice bilalgursen/liquid-glass (THIRD_PARTY_LICENSES.md). Safari и reduced motion проверять точечно.

### Cult UI
Открытые анимированные React-компоненты для shadcn: фоны, вкладки, карточки и стеклянные поверхности. Fluted Glass подходит как отдельная декоративная вставка.

- [GitHub](https://github.com/nolly-studio/cult-ui) · [Лицензия MIT](https://github.com/nolly-studio/cult-ui/blob/d71b1428b811c2779d46ea41b7ef8c9f9c9991c2/LICENSE.md) · [Документация](https://www.cult-ui.com/docs) · [Демо/витрина](https://www.cult-ui.com/docs/components/fluted-glass).
- React/Tailwind v4/Motion. Safari 16.4+ только нижняя граница стека; эффект и производительность проверяются отдельно.

### QODesign Free
Шесть открытых шаблонов панелей и отдельных компонентов в двух версиях: самостоятельный HTML и React/TypeScript. Платные шаблоны qodesign.dev в этот набор не входят.

- [GitHub](https://github.com/teodoravadani/qodesign-free) · [Лицензия MIT](https://github.com/teodoravadani/qodesign-free/blob/9d526b604b6dfa61f4260d000b7f8c23203b8d00/LICENSE) · [Документация](https://github.com/teodoravadani/qodesign-free/blob/9d526b604b6dfa61f4260d000b7f8c23203b8d00/README.md) · [Демо/витрина](https://teodoravadani.github.io/qodesign-free/).
- Автор сообщает проверку актуального iOS Safari для бесплатных примеров; мы её не повторяли. HTML-демо может загружать CDN/ассеты; для офлайна их надо включить локально и сверить лицензии.

### Kesai
Поиск и сравнение публичных UI-библиотек по стеку и компонентам. MIT относится к коду Kesai, а не к индексируемым карточкам, скриншотам или стороннему коду.

- [GitHub](https://github.com/saisharan221/kesai) · [Лицензия MIT](https://github.com/saisharan221/kesai/blob/67d24e2bc1ff1fd191e88b96fa50d940c478c72a/LICENSE) · [Документация](https://kesai.dev/about/methodology) · [Демо/витрина](https://kesai.dev/libraries).
- Каталог, не библиотека React-компонентов. Хостинговые превью и поиск зависят от сети; методология использует Chromium-превью и не подтверждает Safari. Не рекомендован как готовая офлайн-библиотека Electron/Tauri.

### Fancy Components
Открытые React-компоненты для движения текста, подсветки, переходов и декоративных эффектов. Удобная бесплатная замена эффектам для промостраниц.

- [GitHub](https://github.com/danielpetho/fancy) · [Лицензия MIT](https://github.com/danielpetho/fancy/blob/adde0decb77b0e7e12886f9bbdab9eee1660fae5/LICENSE) · [Документация](https://www.fancycomponents.dev/docs/introduction) · [Демо/витрина](https://www.fancycomponents.dev/).
- React/Motion/Tailwind. Тестировать SVG/фильтры и reduced motion в Safari; внешние изображения демо не считать частью MIT-пакета.

### Kokonut UI (Open Source)
Кнопки, карточки и навигация для React из бесплатного реестра. Подходит как замена платным анимированным компонентам; наборы Kokonut Pro не включены.

- [GitHub](https://github.com/kokonut-labs/kokonutui) · [Лицензия MIT](https://github.com/kokonut-labs/kokonutui/blob/fb9e38d87882a357631f376ca0c92e5f8f61764d/LICENSE) · [Документация](https://kokonutui.com/docs) · [Демо/витрина](https://kokonutui.com/).
- React/shadcn/Tailwind v4/Motion. Брать только исходники проверенного MIT-репозитория; Safari 16.4+ нижняя граница Tailwind, не подтверждение всех эффектов.

### ReUI (Open Source)
Прикладные таблицы, диалоги и компоненты для панелей управления. В каталог входит MIT-репозиторий ReUI, без платных шаблонов и материалов.

- [GitHub](https://github.com/keenthemes/reui) · [Лицензия MIT](https://github.com/keenthemes/reui/blob/34c839ca20c576c99b1eb16739509431f1e5e1aa/LICENSE.md) · [Документация](https://reui.io/docs) · [Демо/витрина](https://reui.io/components).
- React 18+/Tailwind v4; Base UI, Radix и TanStack применяются в выбранных компонентах. Проверить размеры пакета таблиц и клавиатуру в Safari/Tauri.

### coss ui
React-компоненты на Base UI: формы, меню, диалоги и готовые композиции. Продолжение Origin UI; не добавлять второй карточкой под старым названием.

- [GitHub](https://github.com/cosscom/ui) · [Лицензия MIT](https://github.com/cosscom/ui/blob/30e2d2bc4fdfa71087dd9d14cb309323023e7fd2/LICENSE) · [Документация](https://coss.com/ui/docs) · [Демо/витрина](https://coss.com/ui/particles).
- React/Base UI/Tailwind v4. Safari 16.4+ минимум стека; доступность и фокус диалогов проверить в конкретном WebView.

## Что не включено

- [im-ansh/LiquidGlass](https://github.com/im-ansh/LiquidGlass): MIT, но 29 открытых TSX-заготовок возвращают текстовые заглушки; рабочего набора или живого демо не подтверждено. Это не одноимённый [рабочий компонент exist08](https://exist08.github.io/liquid-glass-component/).
- [CodeXr UI: Source Code](https://codexrui.com/source-code): распространяемый полный код предлагается платно. Бесплатный просмотр не равен открытым исходникам. У одноимённого публичного GitHub-репозитория Arastoo52 не подтверждена лицензия на рабочую реализацию. Не включено.
- React Bits: не брать лицензию из ярлыка «MIT» в каталоге, в исходном файле заявлены дополнительные условия Commons Clause. Spectrum UI: Apache-2.0 корневого проекта не снимает вопрос прав на перенесённые компоненты; не добавляли без проверки происхождения конкретного кода.
- Из Kesai взяты только четыре проверенных аналога, а не скопирована витрина. Платные Pro-варианты и неподтверждённые библиотеки не включены.

## Чем заменить CodeXr

- **Fancy Components или Cult UI** для заметных переходов, текстовых эффектов и декоративного стекла. Для навигации и анимированных кнопок — **Kokonut UI** из открытой части.
- **coss ui** для форм, меню и диалогов; **ReUI** для плотных таблиц и панелей. Это предпочтительнее декоративных библиотек для рабочих экранов.
- **OpenGlass UI** для лёгкого CSS-стекла в React. **Simple Liquid Glass** для точечного не-React эффекта с явно выделенным фоном и резервным стилем. **Plasma UI** и сложные WebGL-слои оставить для небольших стендов, не переносить в основной интерфейс без замеров.
