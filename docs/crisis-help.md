# Crisis help

`/help/` ("Help right now") gives someone in danger a person to call. The
numbers, the words that bring the help panel up in search and the pages that
carry it are in `frontend/src/lib/crisis.ts`.

## Where the panel shows

- In search and Ask Evangelia, when the words typed sound like someone in
  danger, in any of the site's languages. Such a search is not kept in the
  device's recent searches.
- On the pages listed in `HELP_PAGES`: depression, anxiety, grief and others.
- As a link at the foot of every page.

## Rules for the list

- List a number only once it is confirmed at the line's own site or its
  government's. A wrong number here can cost a life.
- Every other country goes through [Find A Helpline](https://findahelpline.com),
  which checks its listings with the helplines.
- Write "open 24 hours" (`allDay`) only where a source says so.
- Never describe a method of suicide or self-harm anywhere on the site.

## Checking the numbers

Check every number **twice a year**, then change `LINES_CHECKED`; the page
shows that date to readers. Last checked on 31 December 2026, online only: no
number was called.

| Country | Line | Number | Source |
|---|---|---|---|
| United States | 988 Suicide & Crisis Lifeline | 988 | 988lifeline.org/get-help |
| Canada | 9-8-8 Suicide Crisis Helpline | 988 | 988.ca |
| United Kingdom | Samaritans | 116 123 | samaritans.org |
| Costa Rica | Línea Aquí Estoy (not all day; 911 otherwise) | 800 273 7869 | UCR directory, August 2026 (obs.ucr.ac.cr); Find A Helpline |
| Mexico | Línea de la Vida | 800 911 2000 | UAM ombudsman directory 2026 (defensoria.uam.mx); Find A Helpline |
| Spain | Línea 024 | 024 | sanidad.gob.es/linea024 |
| Brazil | CVV | 188 | cvv.org.br, report for the 2nd quarter of 2026 |
| France | 3114 | 3114 | sante.gouv.fr |
| India | Tele-MANAS | 14416 | pib.gov.in |
| Philippines | NCMH Crisis Hotline (hours not confirmed) | 1553 | Manila Bulletin, January 2026, reporting the Department of Health |
| Indonesia | Healing119 | 119, extension 8 | kesprimkom.kemkes.go.id |
| Japan | よりそいホットライン | 0120-279-338 | mhlw.go.jp |
| South Korea | 자살예방 상담전화 | 109 | korea.kr |
| China | 心理援助热线 (hours not confirmed) | 12356 | news.cn (Xinhua), May 2025 |
