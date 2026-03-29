#!/usr/bin/env bash

set -u

DEFAULT_RUNTIME="30s"
runtime="$DEFAULT_RUNTIME"
open_report=1

args=()
has_runtime=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    -t|--run-time)
      has_runtime=1
      args+=("$1")
      shift
      if [[ $# -gt 0 ]]; then
        args+=("$1")
        runtime="$1"
      fi
      ;;
    --no-open)
      open_report=0
      ;;
    *)
      args+=("$1")
      ;;
  esac
  shift
done

if [[ $has_runtime -eq 0 ]]; then
  args+=("-t" "$runtime")
fi

timestamp="$(date +%Y%m%d_%H%M%S)"
report_path="reports/report_${timestamp}.html"
mkdir -p reports

set +e
locust --headless "${args[@]}" --html "$report_path"
locust_exit=$?
set -e

# Keep a stable filename for quick access.
cp "$report_path" "reports/report.html"

echo "Generated report: $report_path"
echo "Latest report    : reports/report.html"

if [[ $open_report -eq 1 ]]; then
  open "$report_path" >/dev/null 2>&1 || true
fi

exit $locust_exit
