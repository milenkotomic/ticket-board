#!/bin/bash
# Prepares the run's working directory. Runs only with --scaffold.
set -e
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p evals/fixtures
cp "$here/../fixtures/notes-spec.md" evals/fixtures/
