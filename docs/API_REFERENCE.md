# API EduGuide TN

## Authentification

- `POST /api/auth/register`
  - corps : `{ full_name, email, password, serie?, score_bac?, gouvernorat? }`
- `POST /api/auth/login`
  - corps : `{ email, password }`
- `GET /api/auth/me`

## Filières

- `GET /api/programs`
  - filtres possibles : `search`, `category`, `city`, `bac_type`, `university`, `limit`
- `GET /api/programs/:id`
- `POST /api/programs/compare`
  - corps : `{ program_ids: [1, 2, 3] }`

## Recommandation

- `POST /api/recommendations/analyze`
  - authentification requise
  - corps : questionnaire académique complet

## Historique

- `GET /api/history`
- `GET /api/history/:id`
- `DELETE /api/history/:id`

## Métadonnées

- `GET /api/meta/options`
- `GET /api/meta/stats`

## Santé

- `GET /api/health`
