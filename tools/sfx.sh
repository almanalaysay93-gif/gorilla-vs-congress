# the free sounds that are still missing, two tries each
S=~/.claude/skills/pinoy-3d-motion-factory/factory/sfx_get.py; export PYTHONIOENCODING=utf-8; D="$1"
get(){ [ -s "$D/sfx_sources/$1.mp3" ] && return; for k in 1 2 3; do timeout 50 python $S "$D" "$1" "$2" $k >/dev/null 2>&1 && { echo ok $1; return; }; rm -f "$D/sfx_sources/$1.mp3"; done; echo missing $1; }
get scream "crowd scream" & get roar "gorilla" & get cheer "crowd cheer" & get murmur "crowd talking" & wait
get stomp "metal footstep heavy" & get door "door slam" & get boom "impact boom" & get buzzer "alarm clock" & wait
get splash "water pour glass" & get thud "body fall" & get growl "gorilla growl roar monster" & wait
