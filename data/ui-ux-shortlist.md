# Шорт-лист компонентов UI/UX

Рекомендации, не интеграция. Полная проверка источников и прав — в [аудите](ui-ux-audit.md).

| Задача | Первый выбор | Что сделать и чего не делать |
| --- | --- | --- |
| Liquid Glass, основа | [CSS backdrop-filter](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/backdrop-filter) + непрозрачный fallback | Достаточно для большинства экранов. Направленный свет, граница и мягкий градиент; не перекрывать текст и не размывать весь скролл-контейнер. |
| Liquid Glass, оптический пилот | [Simple Liquid Glass Web Component](https://github.com/lucaperullo/simple-liquid-glass#framework-agnostic-web-component--liquid-glass); [Sam Asante](https://glass.samasante.com/?view=docs) для React | Один небольшой виджет в демо Web-UI-Kit, а не полноэкранный фильтр. В Safari проверить источник фона, запасной CSS-режим и аппарат без WebGL. Magic UI [Progressive Blur](https://magicui.design/docs/components/progressive-blur) — размытие, не рефракция. |
| Навигация | [Component Gallery Tabs](https://component.gallery/components/tabs/), [Glide Pill Tabs](https://microkit.co/components/glide-pill-tabs) как реактивный референс | Для действующего FORMA Dock сохранить утверждённую позицию: `fixed; left:50%; transform:translateX(-50%); bottom:2px; width:87%; height:68px`. [Magic UI Dock](https://magicui.design/docs/components/dock) демонстрирует hover, не заменяет сенсорный Dock. |
| Карточки | [shadcn Card](https://ui.shadcn.com/docs/components/base/card) для React; [Uiverse Cards](https://uiverse.io/ui/card-components) для идей CSS | Сначала статическая карточка с читабельностью и правильной областью нажатия. Для каталога — ленивые изображение и листинг, без JS-анимации на каждой карточке. Для FORMA не заменять проверенные фото техники. |
| Таблицы и списки | [shadcn Table](https://ui.shadcn.com/docs/components/base/table), [Data Table](https://ui.shadcn.com/docs/components/base/data-table), [Component Gallery Table](https://component.gallery/components/table/) | HTML-таблица для простых данных; TanStack только если действительно нужны составные фильтры, сортировка и выбор. Сохранять заголовки, длинные названия и понятный клавиатурный порядок. |
| Диалоги | [shadcn Dialog](https://ui.shadcn.com/docs/components/base/dialog), [Sheet](https://ui.shadcn.com/docs/components/base/sheet), [Component Gallery Modal](https://component.gallery/components/modal/) | Управление фокусом, Escape, возврат фокуса и прокрутка; для Vanilla сначала штатный dialog с проверенной поддержкой. [Morphing Dialog](https://motion-primitives.com/docs/morphing-dialog) — только над функциональным поведением. |
| Свойства и панели | [shadcn Field](https://ui.shadcn.com/docs/components/base/field), [Resizable](https://ui.shadcn.com/docs/components/base/resizable), [Tree view](https://component.gallery/components/tree-view/) | В React Resizable добавляет react-resizable-panels; сделать доступным с клавиатуры. В wxPython/WPF повторить проверенное поведение нативными контролами. Точный ввод не заменять перетаскиванием; [Scrub Number Field](https://microkit.co/components/scrub-number-field) только как добавочный жест в некритичном UI. |
| Микроанимации | [Focus Input](https://microkit.co/components/focus-input), [Progress Ring Check](https://microkit.co/components/progress-ring-check), [Anime.js](https://animejs.com/documentation/) | Использовать transform/opacity и системное reduced motion. Не привязывать расчёт таймера, статус сохранения или логику станка к завершению анимации. Пакет Motion не нужен для одного индикатора. |

## Применимость по проектам

| Проект | Что было бы полезно | Что не внедрять |
| --- | --- | --- |
| ResourceHub-Catalog | Component Gallery для доступных фильтров/таблиц; DESIGNmd для токенов; каталог уже получает данные и ссылки | Новый UI-фреймворк, сетевые Runtime-компоненты, импорт чужих медиа |
| Web-UI-Kit | Свой набор, затем shadcn в React-слое; CSS-варианты MicroKit; отдельное демо Liquid Glass с переключаемым fallback | Републикация Jiro/Pro-наборов и контента маркетплейса |
| FORMA AI | Appshot для витрины; минимальный CSS/Anime.js для статуса подхода и прогресса; Glass-пилот отдельно | Перепозиционирование Dock, подмена карточек, эффекты на каждом элементе, пересчёт таймера по кадрам |
| CNC-Cutting-Calc | Component Gallery для полей, ошибок и настроек; одна CSS-индикация сохранения | Реалтайм-размытие в рабочих формах, React-миграция ради полей, анимированные числовые расчёты |
| CNC Contour, Simulator-828-MPF | Нативный для веба диалог и компактная панель свойств; шорткаты, читаемые таблицы и список слоёв | Декор поверх канвы, вмешательство в CAD/CNC-расчёты, WebGL-эффекты поверх тяжёлой рабочей области |
| pumb-card, Aaa1/TURN·MILL PRO, Times CNC, Coffee Pay, Part Counter | Только отдельные CSS-паттерны фокуса и статуса; ассеты локально; проверять изоляцию кешей приложений | Общий SW-кеш, CDN-обязательства, React-обвязка ради одной кнопки |
| ROZFOOD Laser / Laser-TEST (wxPython) | Component Gallery: дерево, разделители и таблицы как референс; DESIGNmd для описания утверждённых токенов; реализовывать штатными wx-контролами | React, шейдер стекла и WebView ради визуального сходства; не менять утверждённый Concept r2 |
| LaserStudio PRO и DriverVault (Windows/WPF) | Референсы диалогов, раскладка формы и токены; PNG или проверенный SVG как локальные ассеты | React-библиотеки как нативные компоненты и переделка рабочего стека |
| EZCAD2 RU Menu3 Shift | Функциональный эталон и отдельная документация | Никаких изменений рабочего приложения |
| Я Є. Україна | mapcn лишь для отдельной географической подложки после проверки прав, производительности и офлайна; локальные иллюстрации по необходимости | Замена пиксельной сетки картой, использование CARTO по одной только MIT-лицензии mapcn |
| Hochu | Appshot для стор-референса, Kitbitz/3dicons для локальных иллюстраций | Web-компоненты вместо нативных Android-контролов |
| Lens AI Pro | Appshot для витрины, токены/иконки после проверки в SwiftUI | React/JS в нативный интерфейс; оптимизация изображения не должна влиять на обработку фото |

### Приоритет

1. **Без новой зависимости:** паттерны форм, таблиц и статусы на текущем стеке. Это даёт больше пользы действующим проектам, чем ещё один визуальный пакет.
2. **В изоляции:** один небольшой образец Simple Liquid Glass и вариант CSS-only. На одинаковой сцене сравнить размер чанка, прокрутку, читаемость и режим без WebGL. На 320/375/393/430 CSS px проверить клавиатуру и touch, затем Safari и standalone на физическом iPhone. До этого не переносить в FORMA.
3. **В React-проекте:** выбрать shadcn как основу, а декоративные компоненты импортировать по одному с правами и тестами. Не менять дизайн, пока результат не утверждён.
