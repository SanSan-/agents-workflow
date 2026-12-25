# Agents Workflow

**Русский** · [English](https://github.com/SanSan-/agents-workflow/blob/en/README.md)

Набор инструкций и навыков для ИИ-агентов, которые работают с кодом и документацией. Он помогает агенту уточнить требования, выбрать решение, проверить результат и продолжить задачу после перерыва.

## Как пользоваться

Начните с [AGENTS.md](AGENTS.md). В [карте инструкций](instructions/README.md) указано, какие правила действуют всегда и какие нужны для конкретной задачи. При переносе сохраните взаимное расположение `AGENTS.md`, `instructions/`, `skills/` и `tools/`. Если у проекта уже есть свои инструкции, объедините правила с учётом его требований.

## Навыки

| Задача | Навык |
|---|---|
| Выбрать алгоритм и оценить время и память | [optimization-guidance](skills/optimization-guidance/SKILL.md) |
| Проверить границы модулей, зависимости и обработку отказов | [check-design-patterns](skills/check-design-patterns/SKILL.md) |
| Найти противоречия в документации и сверить её с реализацией | [project-docs-check](skills/project-docs-check/SKILL.md) |
| Разобрать источник и проверить расчёты | [make-book-notes](skills/make-book-notes/SKILL.md) |
| Оценить применимость рекомендаций к проекту | [analyze-project-by-book](skills/analyze-project-by-book/SKILL.md) |
| Разобрать и устранить замечания SonarQube | [fix-sonar](skills/fix-sonar/SKILL.md) |

Например, при разборе повторной отправки платежа агент проверит, [когда повтор безопасен](skills/check-design-patterns/guides/systems/retry-effects.md), и [рассчитает предельное число обращений](skills/optimization-guidance/guides/systems/limit-remote-work.md).

В этой редакции агент отвечает по-русски. Часть справочных материалов написана на английском. [Каталог алгоритмов](skills/optimization-guidance/catalog.md) и [каталог проектных решений](skills/check-design-patterns/catalog.md) можно читать напрямую. Для поиска по ним из командной строки нужен Python 3.9 или новее. Для [проверки формул Markdown](tools/md_to_pdf/check_math_html.py) дополнительно нужен Pandoc.
