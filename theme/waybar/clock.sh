#!/bin/sh
# Japanese date: 12月27日(日) 14:05. The tooltip shows this month's calendar.
set -- $(date '+%-m %-d %u %H:%M'); d=$(echo '月 火 水 木 金 土 日' | cut -d' ' -f"$3")
c=$(cal 2>/dev/null | sed 's/ *$//' | awk '{printf "%s\\n", $0}')
printf '{"text":"%s月%s日(%s) %s","tooltip":"<tt>%s</tt>"}\n' "$1" "$2" "$d" "$4" "$c"
