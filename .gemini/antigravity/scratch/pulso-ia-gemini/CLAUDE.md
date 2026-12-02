# PULSO a la IA — CLAUDE.md

Newsletter semanal de IA de EMPRENDEDORES.LTD. **En producción**: sale sola cada lunes por cron.
Ruta actual: `~/.gemini/antigravity/scratch/pulso-ia-gemini`. Está versionado dentro del repo del home
(`Ricardowec51/DevOps`), así que **nunca uses `git add -A`**: agrega archivo por archivo.
**Se mudará a `/Volumes/Externo`** (ver "Mudanza" abajo).

## Cómo funciona (verificado en el código, 2026-12-02)
RSS → `pulso_curator.py` → **Codex CLI** (`codex exec`, curación) → `pulso_publisher.py` (.docx corporativo)
→ copia a `/Volumes/Externo/PULSO_a_la_IA/documentos` (`storage.external_dir`) + correo de aviso.
- ⚠️ El README todavía dice "Qwen vía Ollama": está desactualizado. Manda el código (`generate_with_codex`).
- Dashboard opcional: backend Express `backend/server.js` (:4001) + frontend React/Vite `frontend/` (:5173).

## Comandos
```bash
./.venv/bin/python3 pulso_curator.py --dry-run          # prueba: sin enviar correo
bash pulso_cron.sh --dry-run                            # prueba del wrapper del cron
./.venv/bin/python3 pulso_curator.py --send-only <docx> <edición>   # solo reenviar
./pulso_start.sh start|status|stop                      # dashboard (o el comando global `pulso`)
./.venv/bin/python3 generar_especial.py especiales/<slug>.json [salida.docx]   # edición especial (skill pulso-edicion-especial)
```
Cron (`crontab -l`, marca `# pulso-ia`): lunes 8:00 `pulso_cron.sh`; 9:00 `pulso_cron.sh --notify`,
que reintenta y avisa por correo si falla. Log: `logs/cron.log`.
El wrapper no repite: si existe `cache/edition_N.sent`, sale; si el .docx existe pero no se envió, solo reenvía.

## Mapa
| Archivo | Qué hace |
|---|---|
| `pulso_curator.py` | Pipeline completo, curación con Codex, envío |
| `pulso_publisher.py`, `pulso_banner.py` | Diseño del .docx y banner de portada |
| `pulso_cron.sh`, `pulso_notify_fail.py` | Cron con preflight de sesión de Codex y alerta de fallo |
| `generar_especial.py`, `especiales/` | Ediciones especiales (JSON por edición, `PLANTILLA.json`) |
| `config.yaml` | **Credenciales (SMTP, etc.): ignorado en git, permisos 600, nunca leerlo en voz alta ni copiarlo** |
| `SKILL.md` | Criterios editoriales y de maquetación |

## Reglas
- No corras `pulso_curator.py` sin `--dry-run` salvo que Ricardo lo pida: envía correos reales.
- Un cambio en la curación o en el diseño se prueba primero con `--dry-run`, y se revisa el .docx generado.
- Alertas: solo de fallos. Nunca un correo de "todo OK".
- Commit solo cuando Ricardo lo pida, archivo por archivo, revisando el diff por secretos.

## Mudanza al Externo (pendiente; requiere el respaldo de Time Machine terminado)
1. Copiar a `/Volumes/Externo/pulso-ia` (sin `node_modules`, `.venv` ni `__pycache__`: se regeneran).
2. Decidir el repo: hoy vive dentro de DevOps. Lo propio es un repo propio, a decidir con Ricardo.
3. Recrear `.venv` y `npm install`, y probar `pulso_cron.sh --dry-run` desde la ruta nueva.
4. Agregar al cron un chequeo: si `/Volumes/Externo` no está montado, enviar correo de alerta y salir.
5. Actualizar las rutas en el crontab, `~/.local/bin/pulso`, las skills `pulso-ia` y `pulso-edicion-especial`,
   el `CLAUDE.md` global y la memoria. Recién entonces borrar la copia del home.

## Trampas
- La skill `pulso-ia` apunta a la ruta vieja `~/Downloads/pulso-final` y habla de curación con Claude:
  está desactualizada respecto a este repo.
- cron arranca con un PATH mínimo: `pulso_cron.sh` exporta el PATH para encontrar `codex`.
- Si Codex pierde la sesión, el cron aborta y avisa: hay que correr `codex login`.
