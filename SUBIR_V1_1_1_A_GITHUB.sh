#!/usr/bin/env bash
# CIRCO DIMENSIONAL 2 v1.1.1 — PUBLICADOR SEGURO
# Sube todo el proyecto aprobado a GitHub y crea etiqueta sin sobrescribir v1.0.0.
# GitHub Actions genera automáticamente la Release, AppImage y EXE.
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
if [[ -f "$ROOT/Circo-Dimensional-2/circo/config.py" ]]; then
  SOURCE="$ROOT/Circo-Dimensional-2"
elif [[ -f "$ROOT/circo/config.py" ]]; then
  SOURCE="$ROOT"
else
  echo 'ERROR: ejecuta este script desde el ZIP completo descomprimido.' >&2
  exit 2
fi

REMOTE="${CIRCO_REMOTE:-https://github.com/OnRail76/Circo-Dimensional-2.git}"
BRANCH='main'
TAG='v1.1.1'
for command in git rsync python3; do
  if ! command -v "$command" >/dev/null 2>&1; then
    echo "ERROR: necesitas instalar $command antes de publicar." >&2
    exit 2
  fi
done

if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
  gh auth setup-git >/dev/null
fi

if ! grep -Fq 'VERSION = "1.1.1"' "$SOURCE/circo/config.py"; then
  echo 'ERROR: el proyecto no marca la versión oficial 1.1.1.' >&2
  exit 2
fi
for asset in assets/sprites/pulpo_espectro.png assets/sprites/pulpo_primordial.png docs/MODO_COOPERATIVO_DOM_Y_OLI.md RELEASE_NOTES_v1.1.1.md; do
  if [[ ! -s "$SOURCE/$asset" ]]; then
    echo "ERROR: falta el archivo esencial $asset" >&2
    exit 2
  fi
done

if ! git config user.name >/dev/null || ! git config user.email >/dev/null; then
  echo 'ERROR: falta configurar nombre/email de Git para firmar el commit.' >&2
  echo 'Ejemplo (ajusta tus datos):' >&2
  echo '  git config --global user.name "Tony C. Ware"' >&2
  echo '  git config --global user.email "TU_EMAIL_DE_GITHUB"' >&2
  exit 2
fi

WORK="$(mktemp -d "${TMPDIR:-/tmp}/circo-v111-XXXXXXXX")"
trap 'rm -rf "$WORK"' EXIT
echo 'Clonando la rama estable de GitHub...'
git clone --quiet --single-branch --branch "$BRANCH" "$REMOTE" "$WORK/repo"
cd "$WORK/repo"

if git ls-remote --exit-code --tags origin "refs/tags/$TAG" >/dev/null 2>&1; then
  echo "La etiqueta $TAG ya existe. No modifico la versión publicada." >&2
  exit 2
fi

# Actualizar, NUNCA borrar los ficheros que ya hay en GitHub.
# Mantener workflows de v1.0.0, releases antiguas, documentación, etc.
echo 'Sincronizando los fuentes y recursos completos (sin borrar archivos existentes)...'
rsync -a --checksum --exclude=.git/ --exclude=.venv/ --exclude=.build/ --exclude=dist/ --exclude=build/ --exclude=__pycache__/ --exclude=.pytest_cache/ --exclude="*.pyc" --exclude="*.orig" --exclude=.github/workflows/portables.yml --exclude=.github/workflows/publicar-release-v1.yml --exclude=.github/workflows/release-v111.yml "$SOURCE/" ./

# Requiere workflow instalado (se añadió desde ChatGPT a main).
if [[ ! -s .github/workflows/release-v111.yml ]]; then
  echo 'ERROR: falta el workflow automático release-v111.yml en GitHub.' >&2
  exit 2
fi

git add -A
if git diff --cached --quiet; then
  echo 'No hay diferencias con main. No creo un commit vacío.' >&2
  exit 2
fi
echo 'Archivos actualizados:'
git diff --cached --stat
git commit -m 'Circo Dimensional 2 v1.1.1 — Dom + Oli, Primordial y correcciones'
git tag -a "$TAG" -m 'Circo Dimensional 2 v1.1.1 — edición cooperativa oficial'

echo "Publicando main y $TAG de manera atómica, SIN forzar ramas ni etiquetas..."
git push --atomic origin "$BRANCH" "refs/tags/$TAG"
echo
echo '¡PUBLICADO! GitHub Actions compilará los ejecutables y creará la Release.'
echo 'Acciones: https://github.com/OnRail76/Circo-Dimensional-2/actions'
echo 'Release:  https://github.com/OnRail76/Circo-Dimensional-2/releases/tag/v1.1.1'
echo 'La v1.0.0 anterior permanece intacta.'
