# Mapa de íconos · de Material Icons Round a Material Symbols Rounded

- **Para qué:** la **08-06** reemplaza la fuente de íconos por SVG propios. Este mapa fija la familia nueva para no migrar dos veces (RDA-032). La Épica 15 lo usa después.
- **Familia:** Material Symbols Rounded, de Google, licencia Apache 2.0. Es la versión vigente de la familia que usa hoy la aplicación, que Google ya no actualiza.
- **Archivos:** los SVG ya están en [`referencias/recursos/iconos/`](referencias/recursos/iconos/), tomados del paquete `@iconify-json/material-symbols` 1.2.103 el 2026-12-15. **No hace falta instalar Iconify ni ninguna dependencia:** se copian a `static/icons/`.
- **Regla:** cualquier ícono de otra familia necesita autorización del desarrollador.

## Cómo se usan

- Con el parcial o la etiqueta de plantilla de la 08-06, insertados en la página (`<svg>` en línea). Todos usan `fill="currentColor"`: toman el color del texto.
- Tamaños: 18, 20, 24 y 28 px.
- Decorativo: `aria-hidden="true"`. Si el botón tiene solo el ícono, el `aria-label` va en el botón.
- Por defecto, la variante de trazo (`-outline`). La rellena, solo para un estado o para el ítem activo del menú.
- El indicador de envío (`autorenew`, girando) puede pasar a `progress-activity`.

## Equivalencias

Leídas en las plantillas y en `index.js` de `main` = `e20300c`: 114 nombres y 280 usos directos. «Usos» en 0 significa que el nombre se elige con una condición de la plantilla o viene de `base_datos.py`. Volver a buscar al ejecutar la 08-06: puede haber íconos nuevos.

| Hoy | SVG nuevo | Usos | Nota |
| :-- | :-------- | ---: | :--- |
| `account_balance` | `account-balance-outline.svg` | 2 |  |
| `add` | `add-outline.svg` | 3 |  |
| `add_box` | `add-box-outline.svg` | 1 |  |
| `add_circle` | `add-circle-outline.svg` | 3 |  |
| `add_circle_outline` | `add-circle-outline.svg` | 2 |  |
| `add_shopping_cart` | `add-shopping-cart-outline.svg` | 2 |  |
| `analytics` | `analytics-outline.svg` | 5 |  |
| `arrow_back` | `arrow-back-outline.svg` | 9 |  |
| `arrow_drop_down` | `arrow-drop-down-outline.svg` | 0 |  |
| `arrow_drop_up` | `arrow-drop-up-outline.svg` | 0 |  |
| `arrow_forward` | `arrow-forward-outline.svg` | 2 |  |
| `assignment` | `assignment-outline.svg` | 1 |  |
| `assignment_late` | `assignment-late-outline.svg` | 1 |  |
| `attach_money` | `attach-money-outline.svg` | 3 |  |
| `auto_fix_high` | `published-with-changes.svg` | 2 | No existe. Acompaña a «convertir cotización»: se elige por significado |
| `autorenew` | `autorenew-outline.svg` | 3 |  |
| `backup` | `backup-outline.svg` | 1 |  |
| `badge` | `badge-outline.svg` | 1 |  |
| `cached` | `cached-outline.svg` | 2 |  |
| `calendar_today` | `calendar-today-outline.svg` | 2 |  |
| `calendar_view_week` | `calendar-view-week-outline.svg` | 2 |  |
| `cancel` | `cancel-outline.svg` | 2 |  |
| `chat` | `chat-outline.svg` | 2 |  |
| `check` | `check-outline.svg` | 1 |  |
| `check_circle` | `check-circle-outline.svg` | 11 |  |
| `chevron_left` | `chevron-left-outline.svg` | 2 |  |
| `chevron_right` | `chevron-right-outline.svg` | 2 |  |
| `close` | `close-outline.svg` | 2 |  |
| `cloud_done` | `cloud-done-outline.svg` | 2 |  |
| `cloud_download` | `cloud-download-outline.svg` | 1 |  |
| `contacts` | `contacts-outline.svg` | 1 |  |
| `contrast` | `contrast-outline.svg` | 1 |  |
| `credit_card` | `credit-card-outline.svg` | 2 |  |
| `dark_mode` | `dark-mode-outline.svg` | 1 |  |
| `dashboard` | `dashboard-outline.svg` | 1 |  |
| `delete` | `delete-outline.svg` | 10 |  |
| `delete_forever` | `delete-forever-outline.svg` | 5 |  |
| `description` | `description-outline.svg` | 2 |  |
| `dns` | `dns-outline.svg` | 3 |  |
| `done_all` | `done-all-outline.svg` | 1 |  |
| `download` | `download-outline.svg` | 3 |  |
| `edit` | `edit-outline.svg` | 10 |  |
| `edit_note` | `edit-note-outline.svg` | 1 |  |
| `email` | `mail-outline.svg` | 3 | Cambia de nombre |
| `error` | `error-outline.svg` | 2 |  |
| `error_outline` | `error-outline.svg` | 4 |  |
| `event` | `event-outline.svg` | 3 |  |
| `event_available` | `event-available-outline.svg` | 1 |  |
| `expand_more` | `expand-more.svg` | 6 |  |
| `fact_check` | `fact-check-outline.svg` | 1 |  |
| `filter_list` | `filter-list-outline.svg` | 1 |  |
| `gpp_bad` | `gpp-bad-outline.svg` | 7 |  |
| `groups` | `groups-outline.svg` | 2 |  |
| `help_outline` | `help-outline.svg` | 1 |  |
| `history` | `history-outline.svg` | 2 |  |
| `home` | `home-outline.svg` | 2 |  |
| `image` | `image-outline.svg` | 1 |  |
| `image_not_supported` | `image-not-supported-outline.svg` | 1 |  |
| `inbox` | `inbox-outline.svg` | 1 |  |
| `info` | `info-outline.svg` | 12 |  |
| `insights` | `monitoring.svg` | 2 | No existe |
| `inventory` | `inventory-outline.svg` | 1 |  |
| `inventory_2` | `inventory-2-outline.svg` | 8 |  |
| `library_add` | `library-add-outline.svg` | 1 |  |
| `light_mode` | `light-mode-outline.svg` | 1 |  |
| `list_alt` | `list-alt-outline.svg` | 3 |  |
| `local_fire_department` | `local-fire-department-outline.svg` | 1 |  |
| `lock` | `lock-outline.svg` | 1 |  |
| `lock_clock` | `lock-clock-outline.svg` | 1 |  |
| `login` | `login-outline.svg` | 1 |  |
| `money_off` | `money-off-outline.svg` | 1 |  |
| `open_in_new` | `open-in-new-outline.svg` | 1 |  |
| `payments` | `payments-outline.svg` | 6 |  |
| `pending_actions` | `pending-actions-outline.svg` | 2 |  |
| `people_outline` | `group-outline.svg` | 1 | Cambia de nombre |
| `person` | `person-outline.svg` | 3 |  |
| `person_add` | `person-add-outline.svg` | 3 |  |
| `person_add_alt` | `person-add-outline.svg` | 1 | Cambia de nombre |
| `phone` | `call-outline.svg` | 3 | Cambia de nombre en la familia nueva |
| `picture_as_pdf` | `picture-as-pdf-outline.svg` | 1 |  |
| `pie_chart` | `pie-chart-outline.svg` | 1 |  |
| `play_arrow` | `play-arrow-outline.svg` | 1 |  |
| `post_add` | `post-add-outline.svg` | 2 |  |
| `print` | `print-outline.svg` | 2 |  |
| `priority_high` | `priority-high-outline.svg` | 1 |  |
| `receipt_long` | `receipt-long-outline.svg` | 2 |  |
| `refresh` | `refresh-outline.svg` | 6 |  |
| `remove_circle_outline` | `do-not-disturb-on-outline.svg` | 1 | Cambia de nombre |
| `request_quote` | `request-quote-outline.svg` | 4 |  |
| `save` | `save-outline.svg` | 7 |  |
| `savings_off` | `money-off.svg` | 1 | No existe. Acompaña a «sin pagos» |
| `science` | `science-outline.svg` | 1 |  |
| `search` | `search-outline.svg` | 4 |  |
| `send` | `send-outline.svg` | 1 |  |
| `sentiment_dissatisfied` | `sentiment-dissatisfied-outline.svg` | 1 |  |
| `sentiment_satisfied` | `sentiment-satisfied-outline.svg` | 1 |  |
| `sentiment_very_satisfied` | `sentiment-very-satisfied-outline.svg` | 1 |  |
| `settings_backup_restore` | `settings-backup-restore-outline.svg` | 2 |  |
| `shield` | `shield-outline.svg` | 1 |  |
| `shopping_cart` | `shopping-cart-outline.svg` | 2 |  |
| `show_chart` | `show-chart-outline.svg` | 1 |  |
| `speed` | `speed-outline.svg` | 1 |  |
| `stars` | `stars-outline.svg` | 1 |  |
| `thumb_up` | `thumb-up-outline.svg` | 1 |  |
| `timer` | `timer-outline.svg` | 3 |  |
| `toc` | `toc-outline.svg` | 2 |  |
| `trending_down` | `trending-down-outline.svg` | 1 |  |
| `trending_up` | `trending-up-outline.svg` | 3 |  |
| `unfold_more` | `unfold-more-outline.svg` | 0 |  |
| `upload_file` | `upload-file-outline.svg` | 1 |  |
| `verified` | `verified-outline.svg` | 1 |  |
| `visibility` | `visibility-outline.svg` | 7 |  |
| `warning` | `warning-outline.svg` | 6 |  |
| `warning_amber` | `warning-outline.svg` | 5 | Cambia de nombre |

## Íconos que agrega la Épica 15

`bar-chart.svg`, `build-outline.svg`, `check-circle.svg`, `close.svg`, `dashboard.svg`, `database-outline.svg`, `edit-calendar-outline.svg`, `error.svg`, `event-busy-outline.svg`, `hard-drive-outline.svg`, `logout.svg`, `menu.svg`, `progress-activity.svg`, `warning.svg`.
