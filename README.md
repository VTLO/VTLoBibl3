<p align="center"><img src="docs/banner.svg" alt="VTLoBibl3" width="100%"></p>

# VTLoBibl3 — pipeline & application

Transforme la liste de lecture *awesome-scalability* (zip fourni) en une base interrogeable (**VTLoBibl3**) et en une application web française autonome, centrée sur des **parcours de mise en route**.

## Démarrer
```bash
./run.sh input/awesome-scalability.zip   # ou : make
make serve                               # http://localhost:8080  (ou ouvrir dist/index.html)
```
Prérequis : Python 3.10+ (aucune dépendance externe), aucun accès réseau pendant la construction.

## Sorties (`dist/`)
| Fichier | Usage |
|---|---|
| `index.html` | L'app : 1 fichier, hors-ligne, mobile-first |
| `vtlobibl3.sqlite` | Base SQL + recherche plein texte (FTS5) + vues `v_topics`, `v_companies` |
| `vtlobibl3.json` / `.csv` | Intégration / tableur (séparateur `;`) |

## Étapes (`pipeline/`)
1. `01_extract` — dézippe (anti zip-slip), empreinte du README
2. `02_parse` — Markdown → entrées + hiérarchie parent/enfant
3. `03_enrich` — libellés FR, entreprise, orateur, format, tags, durée estimée
4. `04_playbooks` — résout `config/playbooks.json` en listes d'identifiants
5. `05_export_db` — JSON, CSV, SQLite
6. `06_validate` — contrôles bloquants (ids, liens, parcours vides, zéro appel réseau)
7. `07_build_app` — injecte la base dans `app/template.html`

## Personnaliser
- Nouveau parcours : `config/playbooks.json` (étapes + sélecteurs `section`, `topic`, `role`, `format`, `title_re`, `diverse`).
- Libellés français : `config/labels_fr.json` · Tags : `config/tags.json`.
- Mise à jour de la source : remplacer le zip, relancer `./run.sh` (CI : `.github/workflows/build.yml`).

## Provenance
Titres, liens et entreprises : exclusivement le README du zip (MIT, © Nguyễn Quốc Bình). Ajouts propres au projet : libellés FR, livrables des parcours, durées estimées, tags déduits des titres.

## Effets visuels et images

- `input/images/` : visuels fournis (originaux) ; `python3 tools/prepare_images.py` les convertit en WebP léger (`app/assets/`, via Pillow, étape ponctuelle).
- Les images sont intégrées en data-URI dans l'unique `dist/index.html` (aucun appel réseau).
- Effets au scroll (un par page/menu) : Désassemblage (accueil), Puzzle (Les clés), Scanner (fiche clé), Livre (Explorer), Persiennes (Entreprises), Volets (Mon plan), Vue éclatée (Pipeline), Concertina (Parcours), Retournement (logos), Dépliage (menu), Volet (étapes), Onde (console).
- `prefers-reduced-motion` : effets figés.
- Les logos fournis sont décoratifs, sans lien d'affiliation.
