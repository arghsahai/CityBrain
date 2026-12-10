#!/bin/bash
# Double-click from the extracted TEST folder. Never updates Git or research.
set -eu
project_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
for candidate in python3.12 /opt/homebrew/bin/python3.12 /usr/local/bin/python3.12; do
  if command -v "$candidate" >/dev/null 2>&1; then
    exec "$candidate" "$project_dir/tools/start_v6_local.py" "$@"
  fi
done
printf '%s\n' 'Python 3.12 is required. Install native Python 3.12, then double-click again.'
printf '%s\n' 'With an existing Homebrew installation: brew install python@3.12'
printf '%s\n' 'No application or research files have been changed.'
if [ -t 0 ]; then read -r -p 'Press Return to close. ' ignored_reply; fi
exit 1
