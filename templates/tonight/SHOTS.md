# Shot library (templates/tonight/shots.py)

Every shot in a story starts on a word of the narration and has to act out what that word says.
Pick the action that literally shows the true sentence, then the action that shows the joke.

35 actions x 11 cameras = 385 base looks, then team colors, who, labels and fx multiply that.

Cameras: wide, tight, low, high, side, behind, front, overhead, push, orbit, dolly

Colors: red, black, navy, blue, royal, sky, green, kelly, gold, yellow, orange, purple, teal, silver, white, maroon, brown, pink, grey, cream

fx: stamp, counter, boos, cheer, confetti, flashes, replay, bug, lower, circle, clock, sign, text

Legacy stages still usable as action "stage:<name>": truck podium therapy arena_boo booth field2041 card radar

## football
- **fb_pass_td** (qb,wr, default cam side): QB throws deep, receiver catches it in the end zone
- **fb_run_td** (rb, default cam side): running back breaks tackles and scores
- **fb_field_goal** (kicker, default cam behind): kick sails through (miss: 1 for wide right)
- **fb_sack** (qb,rusher, default cam side): pass rusher gets home, QB goes down
- **fb_bench** (player,coach, default cam behind): player walks off the field and sits on the bench
- **fb_sub_in** (player, default cam behind): player runs from the sideline into the huddle
- **fb_warmup** (player, default cam behind): someone warms up throwing on the sideline (who: santa etc)
- **fb_gatorade** (coach, default cam tight): players dump the bucket on the coach
- **fb_celebrate** (player, default cam front): team mobs the end zone
- **fb_huddle** (qb, default cam behind): line of scrimmage, pre snap
- **fb_kneel** (qb, default cam behind): victory formation kneel
- **walk_off** (player, default cam behind): slow walk down the tunnel

## court
- **bb_three** (shooter, default cam behind): three pointer swishes; n repeats + counter fx
- **bb_dunk** (dunker, default cam side): player soars and throws it down
- **bb_free_throw** (shooter, default cam behind): free throws, n repeats
- **bb_buzzer** (shooter, default cam behind): half court heave at the buzzer, team mobs him
- **bb_block** (shooter,blocker, default cam side): big man swats the shot
- **bb_bench_party** (player, default cam front): bench goes wild
- **bb_rim** (rim, default cam tight): close on the rim: shake 1, smoke 1, balls rain if n
- **crowd_boo** (no slots, default cam front): arena crowd booing (boos fx auto)
- **crowd_cheer** (no slots, default cam front): arena crowd losing it (confetti)

## rink
- **hk_shootout** (shooter,goalie, default cam behind): skater dekes, puck slides five hole, goal light
- **hk_slapshot** (shooter,goalie, default cam behind): big slapshot from the point, top corner
- **hk_save** (goalie, default cam front): goalie flashes the glove
- **hk_celebrate** (player, default cam front): knee slide into the glass, teammates pile in
- **hk_goal_light** (no slots, default cam tight): close on the net, red light spinning

## diamond
- **mlb_homer** (batter, default cam behind): batter crushes one over the wall
- **mlb_strikeout** (pitcher,batter, default cam behind): pitcher paints the corner, batter whiffs

## pitch
- **soc_goal** (striker,keeper, default cam behind): striker curls it in, keeper dives

## presser
- **presser** (speaker, default cam front): someone at the press podium, camera flashes (who)
- **trophy** (player, default cam front): player hoists the trophy

## office
- **contract** (player,exec, default cam front): player signs the deal (pen down at hit)

## locker
- **locker** (player, default cam front): player alone at his locker (who)

## room
- **therapy** (patient,doc, default cam front): patient on the couch with a doctor (who: kind, hoop, ball, puck, horse)

## studio
- **desk** (anchor, default cam front): anchor at the desk with an over the shoulder box (box)

## Matching rules
- Hockey story: rink actions. Basketball: court. Football: field. Baseball: diamond. Soccer: pitch. Signings, firings, trades: contract, presser, locker.
- A shot must show the thing said on its word. No crowd booing over a goal, no therapy room over a made shot.
- Use team colors close to the real teams (no logos). Name tags only for real people named in the line.
