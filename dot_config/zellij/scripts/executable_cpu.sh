#!/bin/bash
# Instant CPU pressure as % of total cores: 1-min load average / core count.
# Uses load average instead of two /proc/stat samples so there is no blocking
# sleep on every zjstatus refresh.
if [ "$(uname)" = "Darwin" ]; then
    load=$(sysctl -n vm.loadavg | awk '{print $2}')
    ncpu=$(sysctl -n hw.ncpu)
else
    load=$(awk '{print $1}' /proc/loadavg)
    ncpu=$(nproc)
fi
awk -v l="$load" -v n="$ncpu" 'BEGIN { p = l / n * 100; if (p > 100) p = 100; printf "%.0f%%", p }'
