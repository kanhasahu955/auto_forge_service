#!/bin/bash
# Copy documentation images to docs/assets/
# Source: .cursor/projects/.../assets/ (or Cursor-generated location)

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOCS_ASSETS="$SCRIPT_DIR/../docs/assets"
CURSOR_ASSETS="$HOME/.cursor/projects/Users-ashok-sahu-my-applications/assets"

mkdir -p "$DOCS_ASSETS"

for name in architecture-overview organization-flow-8-steps real-world-user-journey database-erd scalability-architecture \
  autoforge-how-it-works autoforge-how-it-helps autoforge-how-it-starts \
  autoforge-tech-stack autoforge-process-flow autoforge-complete-architecture; do
  src="$CURSOR_ASSETS/${name}.png"
  if [ -f "$src" ]; then
    cp "$src" "$DOCS_ASSETS/"
    echo "Copied $name.png"
  else
    echo "Skip: $name.png not found at $src"
  fi
done

echo "Done. Assets in $DOCS_ASSETS"
