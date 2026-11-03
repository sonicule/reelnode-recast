# Camera Moves Read From Clip — SHINK Merged Reel

## Prefix Registry
- `CMV` Camera move read from a reference clip (new in this pass). `CMV-SIG` for long single takes.
- `[EXT-CAM]` marks an entry as a camera-grammar card (no fight discipline). `[EXT-HANDHELD]` marks a move whose feel depends on handheld shake. `[EXT-POV]` marks a first-person or phone-held camera.
- Cross-library hooks point at the built-in camera blocks CAM-M1 to CAM-M8 and their preset names.
- **Notes:** on each card gives the source shot number and timecode in the merged clip, plus the measured motion: `zoom` is total image scale change (>1 = push in), `pan`/`tilt` are total image travel in frame widths/heights, `roll` in degrees, `parallax` in px (high = the camera body travelled, low = it only turned or zoomed). The numbers come from optical flow on a 480 px proxy, so treat them as guides.

## Reference / Briefs

### REF01 — How This Library Was Read
- **Tags:** [REFERENCE] [METHODOLOGY] [EXT-CAM]
- **Summary:** Camera grammar pulled from a 22:47 merged reel (three AI-made shorts joined together), 456 shots, with each standout move turned into a reusable, subject-neutral card.
- **Body:**

Source: camera_read/shink.mp4 (1920x1080, 30 fps). Shots 1-306 are a widescreen action short; 307-391 are a vertical phone-style piece pillarboxed inside the frame; 392-456 are a widescreen side story. Cuts were found with an adaptive content detector; camera motion was measured per frame with tracked features and a similarity fit (translation, scale, roll), and the residual spread was used as a parallax signal to tell a turn (pan/tilt) from a travel (truck/dolly/crane). Every card here was checked by eye against frames from the shot. Subjects are written as {subject} so the move can be reused on any scene. The full 456-shot list with machine labels is in shink_shot_list.csv; machine labels for fast action shots often read subject motion as handheld shake and should be checked.

## Signature Moments

### CMV-SIG01 — Lounge Glide Oner
A single 22-second take that drifts low through a softly lit lounge at dusk: it starts tight on hands at a table, slides past drinks to a seated pair, keeps gliding across furniture at knee height, and ends on a lone figure silhouetted against a wall of glass.

- **Tags:** [SOL] [CIN] [REAL] [EXT-CAM]
- **Duration:** 18–22s
- **Camera:** Low, smooth gimbal glide with gentle drifting arcs, no cuts; framing passes from insert to medium two-shot to wide silhouette.
- **Choreography:** Subjects stay mostly still while the camera does the travelling; each new subject is found by the move, not by a cut; the last beat lands on a figure framed against the horizon.
- **Sound:** Room tone, glass on stone, low conversation, wind against glass.
- **VFX/lighting:** Warm practicals inside against a blue-hour window; heavy foreground blur as the lens passes objects.
- **Cross-library hooks:** CAM-M6 (Fly-Through); CAM-M3 (Crescent Move); CMV-SIG03 (Frost Flyover At Grass Height).
- **Notes:** Shot 24, 0:58.5–1:20.5. Measured: zoom 12.1 accumulated over 22 s, pan 4.2 widths, parallax 1.04 px; it is a steady glide, and the machine label (whip pan) is wrong.

### CMV-SIG02 — Rise From Street To Sky
One 12-second move that starts at street level among buildings, tilts up past the rooftops into open sky, and pushes in on a figure floating high above until they hold a medium shot against flat blue.

- **Tags:** [SOL] [AER] [CIN] [STYL] [EXT-CAM]
- **Duration:** 10–12s
- **Camera:** Low-angle tilt up from street to sky blended with a steady push-in, ending in a medium shot.
- **Choreography:** The figure hangs motionless in the air; scale comes from the move, starting tiny against the sky and growing to fill the frame.
- **Sound:** City hum falls away to high wind and silence.
- **VFX/lighting:** Hard daylight, clean cyan sky, building edges converging at frame edge.
- **Cross-library hooks:** CAM-M8 (Vertical Reveal); CAM-M2 (Tilt Up); CAM-M7 (Slow Push-In).
- **Notes:** Shot 246, 10:08.0–10:20.1. Measured: zoom 2.53, tilt -0.59 heights (upward), roll 7°.

### CMV-SIG03 — Frost Flyover At Grass Height
A 14-second forward glide skimming the tops of dry grass across a valley while a wave of frost spreads ahead of the lens, turning the field white and the river to ice before the camera.

- **Tags:** [SNOW] [CIN] [MYTH] [EXT-CAM]
- **Duration:** 12–14s
- **Camera:** Forward flyover at grass height, slow and level, horizon kept steady.
- **Choreography:** No subject; the environment changes state in front of the camera as it travels.
- **Sound:** Wind through grass hardening into a crackle of freezing ice.
- **VFX/lighting:** Warm golden field cooling to blue-white; frost crawling across the surface.
- **Cross-library hooks:** CAM-M6 (Landscape Sweep); CAM-M6 (Particle Fly-Through).
- **Notes:** Shot 427, 20:35.9–20:49.7. Measured: zoom 1.15, almost no pan or tilt; forward travel shows mainly as parallax in the grass.

### CMV-SIG04 — Ice Run Rear Follow
A 13-second take that starts wide on an ice field, swings in beside a figure, settles behind them, and holds as they sprint away toward a distant threat.

- **Tags:** [SOL] [SNOW] [CIN] [STYL] [EXT-CAM]
- **Duration:** 12–14s
- **Camera:** Push-in from wide that curves into a rear follow, panning right as it lines up behind the runner.
- **Choreography:** Subject starts still, turns, then breaks into a run; the camera keeps them at a fixed distance once it locks on.
- **Sound:** Wind over ice, feet slapping and skidding, cold breath.
- **VFX/lighting:** Overcast silver sky, glare off the ice.
- **Cross-library hooks:** CAM-M4 (Rear Follow); CAM-M3 (Arc Right); CMV34 (Ground-Level Feet Follow).
- **Notes:** Shot 434, 21:09.3–21:22.9. Measured: zoom 3.44, pan 0.20 widths right, low shake.

## Atomic Moves

### CMV01 — Rising Lead Through A Crowd
- **Tags:** [SOL] [CIN] [REAL] [EXT-CAM]
- **Duration:** 4–5s
- **Camera:** The camera backs away ahead of the walking subject while craning up from waist to face, ending in a close-up.
- **Choreography:** Subject walks straight at the lens through a parted crowd; the crowd stays soft behind.
- **Sound:** Footsteps on stone, a crowd murmuring then going quiet.
- **VFX/lighting:** Shallow focus; warm late light in the background.
- **Cross-library hooks:** CAM-M4 (Lead Shot); CAM-M5 (Crane Up).
- **Notes:** Shot 4, 0:08.2–0:13.1. Measured: zoom 0.63 (background shrinks as the camera retreats), tilt -0.26 heights, parallax 1.35.

### CMV02 — Rear Push Through A Crowd
- **Tags:** [SOL] [CIN] [REAL] [EXT-CAM]
- **Duration:** 2–3s
- **Camera:** A slow push in from behind the subject's shoulder toward a crowd standing ahead.
- **Choreography:** Subject stands still with their back to the lens; the crowd faces them.
- **Sound:** Leaves, distant birds, hush of a crowd.
- **VFX/lighting:** Backlit hair, dark wardrobe against foliage.
- **Cross-library hooks:** CAM-M7 (Slow Push-In); CAM-M4 (Rear Follow).
- **Notes:** Shot 1, 0:00.0–0:03.0. Measured: zoom 1.24, low parallax.

### CMV03 — Foreground Figure Push
- **Tags:** [SOL] [CIN] [REAL] [EXT-CAM]
- **Duration:** 3s
- **Camera:** A slow push in that lets a figure in the out-of-focus foreground take over the frame, pulling focus from background to foreground.
- **Choreography:** The background subject keeps working at a desk; the foreground figure turns into frame.
- **Sound:** Room tone, a page turning.
- **VFX/lighting:** Cool window light, rack focus from back to front.
- **Cross-library hooks:** CAM-M8 (Reveal Push); CAM-M7 (Slow Push-In).
- **Notes:** Shot 6, 0:16.8–0:20.1. Measured: zoom 1.07, slight tilt.

### CMV04 — Wide Side Track Through Smoke
- **Tags:** [SOL] [STREET] [CIN] [STYL] [EXT-CAM]
- **Duration:** 1.5–2s
- **Camera:** A wide shot tracking right with the running subject, keeping them small in a smoky space.
- **Choreography:** Subject sprints laterally across frame through smoke.
- **Sound:** Echoing footfalls, hiss of smoke, distant impacts.
- **VFX/lighting:** Overhead strip lights, wet reflective floor.
- **Cross-library hooks:** CAM-M4 (Side Follow); CAM-M1 (Track Right).
- **Notes:** Shot 13, 0:36.9–0:38.6. Measured: pan 0.43 widths, parallax 3.5 (real lateral travel).

### CMV05 — Low Track On A Sliding Vehicle
- **Tags:** [STREET] [CIN] [STYL] [EXT-CAM]
- **Duration:** 3–4s
- **Camera:** A low camera tracking right alongside a vehicle as it slides sideways, drifting slightly down toward the wheels.
- **Choreography:** The vehicle skids broadside; a figure rides on its roof.
- **Sound:** Tyre squeal, metal scraping concrete, spark crackle.
- **VFX/lighting:** Spark trails from the underside, wet floor reflections.
- **Cross-library hooks:** CAM-M4 (Parallel Track); CAM-M1 (Track Right).
- **Notes:** Shot 20, 0:45.0–0:48.5. Measured: pan 0.26, tilt 0.16, parallax 1.24.

### CMV06 — Window Silhouette Rising Push
- **Tags:** [SOL] [CIN] [REAL] [EXT-CAM]
- **Duration:** 5–6s
- **Camera:** From a wide silhouette at a window, the camera pushes in and rises from the legs to the face, ending close.
- **Choreography:** Subject stands still, then turns toward the lens on arrival.
- **Sound:** Wind against glass, distant city.
- **VFX/lighting:** Blue-hour backlight; the face lifts out of silhouette as the camera arrives.
- **Cross-library hooks:** CAM-M5 (Crane Up); CAM-M7 (Slow Push-In); CAM-M8 (Subject Reveal).
- **Notes:** Shot 25, 1:20.5–1:26.5. Measured: zoom 3.87, tilt -0.63, parallax 2.4.

### CMV07 — Rooftop Chase Side Follow
- **Tags:** [SOL] [STREET] [CIN] [STYL] [EXT-CAM] [EXT-HANDHELD]
- **Duration:** 6s
- **Camera:** A handheld side follow keeping pace beside the runner across rooftops, rolling slightly into the turns.
- **Choreography:** Subject runs, vaults a ledge and glances back at the lens.
- **Sound:** Breath, gravel underfoot, wind over the edge.
- **VFX/lighting:** Hard midday sun, dust kicked up.
- **Cross-library hooks:** CAM-M4 (Side Follow); CMV08 (Roof Leap Crane Dive).
- **Notes:** Shot 54, 2:22.0–2:28.3. Measured: pan 0.31, roll 10°, parallax 6.8, shake 5.4.

### CMV08 — Roof Leap Crane Dive
- **Tags:** [SOL] [AER] [CIN] [STYL] [EXT-CAM]
- **Duration:** 6–7s
- **Camera:** The camera follows the subject off a roof edge and dives down over the street below, tilting down as it drops.
- **Choreography:** Subject sprints and leaps across the gap; the camera keeps going past the edge.
- **Sound:** Last footfall, then rushing air.
- **VFX/lighting:** Vertigo depth: the street opens below.
- **Cross-library hooks:** CAM-M5 (Crane Dive); CAM-M4 (Rear Follow).
- **Notes:** Shot 55, 2:28.3–2:35.2. Measured: zoom 3.5, pan 1.04, tilt 1.13 (downward).

### CMV09 — Rushing Chase Of A Thrown Body
- **Tags:** [1v1] [STREET] [STR] [CIN] [STYL] [EXT-CAM]
- **Duration:** 3–4s
- **Camera:** The camera rushes forward down the street after a body thrown away from the lens, rolling as it goes.
- **Choreography:** Subject is launched away from the lens and skids along the road.
- **Sound:** Impact thud, body scraping asphalt, debris rain.
- **VFX/lighting:** Dust wake, motion blur.
- **Cross-library hooks:** CAM-M7 (Dolly Rush); CAM-M7 (Impact Push).
- **Notes:** Shot 59, 2:40.7–2:44.5. Measured: zoom 6.8, roll -11°, parallax 4.3.

### CMV10 — Pan With Foreground Debris
- **Tags:** [SOL] [STREET] [CIN] [REAL] [EXT-CAM]
- **Duration:** 6–7s
- **Camera:** A slow pan left following a walking subject across a ruined street, with rubble crossing the foreground.
- **Choreography:** Subject walks steadily across frame, unhurried.
- **Sound:** Footsteps on grit, distant fires, settling debris.
- **VFX/lighting:** Haze, dulled daylight, foreground out of focus.
- **Cross-library hooks:** CAM-M2 (Pan Left); CAM-M8 (Object Reveal).
- **Notes:** Shot 66, 3:10.9–3:17.7. Measured: pan -0.64 widths, low parallax (a true pan).

### CMV11 — Push Through A Broken Wall
- **Tags:** [SOL] [CIN] [STYL] [EXT-CAM]
- **Duration:** 7–8s
- **Camera:** The camera pushes in through a hole in the wall into a dust-filled room, then settles on a figure lying on the floor.
- **Choreography:** No action during the move; the subject is found at the end.
- **Sound:** Falling grit, ringing silence after an impact.
- **VFX/lighting:** Light shafts cutting through dust.
- **Cross-library hooks:** CAM-M6 (Particle Fly-Through); CAM-M8 (Reveal Push).
- **Notes:** Shot 84, 3:55.5–4:03.2. Measured: zoom 1.93, slight tilt up.

### CMV12 — Descending Body Reveal
- **Tags:** [SOL] [CIN] [MYTH] [EXT-CAM]
- **Duration:** 6s
- **Camera:** Starting close on the neck, the camera cranes down and pulls back along the body, tracking left until a coiled tail is revealed on the ground.
- **Choreography:** Subject is still; the transformation is shown by the camera's path.
- **Sound:** Scales shifting, low breath.
- **VFX/lighting:** Iridescent teal scales against grey rubble.
- **Cross-library hooks:** CAM-M8 (Reveal Pull); CAM-M5 (Crane Down).
- **Notes:** Shot 88, 4:12.5–4:18.7. Measured: zoom 0.74, pan -0.47, tilt 0.55 (downward).

### CMV13 — Scale Reveal Tilt Up
- **Tags:** [1vM] [CIN] [MYTH] [EXT-CAM]
- **Duration:** 8–10s
- **Camera:** A slow tilt up from a figure at ground level to a giant creature rising over them, ending inside its open jaws.
- **Choreography:** The figure stands their ground; the creature rears up and lunges at the lens.
- **Sound:** Rumble, then a roar that fills the space.
- **VFX/lighting:** Dust and rubble, low sun behind the creature.
- **Cross-library hooks:** CAM-M8 (Vertical Reveal); CAM-M2 (Tilt Up).
- **Notes:** Shot 89, 4:18.7–4:28.8. Measured: tilt -0.48 heights, zoom 1.02.

### CMV14 — Push Through The Dust Cloud
- **Tags:** [1v1] [CIN] [MYTH] [EXT-CAM]
- **Duration:** 6–7s
- **Camera:** A smooth, slow push in through a wall of dust that clears to reveal a fighter and a huge creature locked in a standoff.
- **Choreography:** Both are frozen in a held pose as the camera arrives.
- **Sound:** Muffled wind inside the cloud, then the space opens up.
- **VFX/lighting:** Dense particle haze clearing to hard light.
- **Cross-library hooks:** CAM-M6 (Particle Fly-Through); CAM-M8 (Reveal Push).
- **Notes:** Shot 91, 4:30.7–4:37.7. Measured: zoom 1.83, almost no shake.

### CMV15 — Rolling Dive With A Missile
- **Tags:** [AER] [CIN] [SCIFI] [EXT-CAM]
- **Duration:** 3–4s
- **Camera:** The camera rides alongside a falling missile and rolls with it as both punch down through the clouds toward a city.
- **Choreography:** No figure; the projectile leads and the camera matches its speed.
- **Sound:** Rocket roar, cloud whoosh.
- **VFX/lighting:** Bright cloud tops giving way to grey city.
- **Cross-library hooks:** CAM-M5 (Crane Dive); CAM-M6 (Tunnel Run).
- **Notes:** Shot 110, 5:11.9–5:15.6. Measured: zoom 2.84, roll 36°.

### CMV16 — Chasing An Incoming Projectile
- **Tags:** [AER] [CIN] [SCIFI] [EXT-CAM] [EXT-HANDHELD]
- **Duration:** 8s
- **Camera:** From a wide street view, the camera swings right and pushes in behind an incoming missile, chasing it down to its glowing tail.
- **Choreography:** A fighter on the street is the target; the projectile crosses the frame toward them.
- **Sound:** Approaching rocket scream.
- **VFX/lighting:** Hot exhaust glow, smoke trail.
- **Cross-library hooks:** CAM-M4 (Rear Follow); CAM-M7 (Rapid Push-In).
- **Notes:** Shot 111, 5:15.6–5:24.0. Measured: zoom 1.52, pan 1.24, tilt 0.53.

### CMV17 — Blast Pull-Out
- **Tags:** [STREET] [CIN] [STYL] [EXT-CAM]
- **Duration:** 3s
- **Camera:** The camera is thrown backward fast and rolls away from a fireball as it fills the street.
- **Choreography:** The explosion expands toward the lens.
- **Sound:** Blast, pressure wave, debris.
- **VFX/lighting:** Fire bloom, smoke swallowing the frame.
- **Cross-library hooks:** CAM-M7 (Impact Pull); CAM-M7 (Rapid Pull-Out).
- **Notes:** Shot 114, 5:26.1–5:29.3. Measured: zoom 0.31, roll 11°.

### CMV18 — Rush Into The Crater
- **Tags:** [SOL] [CIN] [SCIFI] [EXT-CAM]
- **Duration:** 4–5s
- **Camera:** Starting from darkness, the camera rushes forward and rolls in on a figure standing in a crater.
- **Choreography:** The figure stands up into a ready stance.
- **Sound:** Settling dust, a low energy hum.
- **VFX/lighting:** Backlit haze, glowing weapon.
- **Cross-library hooks:** CAM-M7 (Dolly Rush); CAM-M8 (Subject Reveal).
- **Notes:** Shot 115, 5:29.3–5:34.1. Measured: zoom 4.15, roll -23°.

### CMV19 — Leading A Speeding Car
- **Tags:** [STREET] [CIN] [STYL] [EXT-CAM]
- **Duration:** 3s
- **Camera:** A low camera racing backward just ahead of a speeding car's nose, dropping toward the road.
- **Choreography:** The car charges at the lens through a ruined street.
- **Sound:** Engine howl, tyres on rubble.
- **VFX/lighting:** Dust plume behind the car.
- **Cross-library hooks:** CAM-M4 (Lead Shot); CAM-M5 (Crane Down).
- **Notes:** Shot 129, 6:03.7–6:07.1. Measured: zoom 0.19 (fast retreat), tilt 0.57.

### CMV20 — Low-Angle Slow Push With Roll
- **Tags:** [MvM] [STREET] [CIN] [STYL] [EXT-CAM]
- **Duration:** 6s
- **Camera:** A low-angle slow push in on two figures standing in the street, adding a gradual Dutch roll as a column of energy erupts behind them.
- **Choreography:** Both figures stay planted, braced.
- **Sound:** Rising roar of wind.
- **VFX/lighting:** Swirling debris, white burst.
- **Cross-library hooks:** CAM-M7 (Slow Push-In).
- **Notes:** Shot 183, 8:18.8–8:24.8. Measured: zoom 1.18, roll 13°.

### CMV21 — Profile Crane Down
- **Tags:** [SOL] [CIN] [MYTH] [EXT-CAM]
- **Duration:** 3–4s
- **Camera:** A close profile shot that pedestals down from the cheek along the neck to the shoulder.
- **Choreography:** Subject is still; scales spread across the skin as the camera descends.
- **Sound:** Faint crackle of skin changing.
- **VFX/lighting:** Soft daylight, teal shimmer.
- **Cross-library hooks:** CAM-M1 (Pedestal Down); CAM-M2 (Tilt Down).
- **Notes:** Shot 199, 9:04.4–9:08.1. Measured: tilt 0.98 heights (downward), zoom 1.00.

### CMV22 — Top-Down Body Glide
- **Tags:** [SOL] [CIN] [MYTH] [EXT-CAM]
- **Duration:** 5–6s
- **Camera:** A top-down shot looking straight at a figure lying on the ground, starting on the face and travelling along the body while pulling back.
- **Choreography:** Subject lies still, arms spread.
- **Sound:** Wind, distant settling rubble.
- **VFX/lighting:** Even overcast light.
- **Cross-library hooks:** CAM-M5 (Top-Down Retreat).
- **Notes:** Shot 247, 10:20.1–10:25.8. Measured: zoom 0.79, tilt -1.10 heights.

### CMV23 — Low Splash Crane Rise
- **Tags:** [WAVE] [CIN] [REAL] [EXT-CAM]
- **Duration:** 3s
- **Camera:** A low camera at water level pushes in and rises as a car cuts through standing water toward it.
- **Choreography:** The car plows past, throwing a sheet of spray.
- **Sound:** Engine, water hiss and slap.
- **VFX/lighting:** Overcast rain light, spray backlit.
- **Cross-library hooks:** CAM-M5 (Low Crane Rise).
- **Notes:** Shot 253, 10:39.3–10:42.1. Measured: zoom 1.22, tilt -0.14, parallax 2.7.

### CMV24 — Slow Dialogue Push
- **Tags:** [1v1] [CIN] [REAL] [EXT-CAM]
- **Duration:** 6s
- **Camera:** A barely-there push in on the seated speaker across a long table, past a soft foreground shoulder.
- **Choreography:** Speaker lifts a cup and talks; no big gestures.
- **Sound:** Quiet room, cup on wood.
- **VFX/lighting:** Single warm practical over the table, cool walls.
- **Cross-library hooks:** CAM-M7 (Slow Push-In).
- **Notes:** Shot 267, 11:23.3–11:29.7. Measured: zoom 1.20, very low shake.

### CMV25 — Insert To Face Tilt Up
- **Tags:** [SOL] [CIN] [REAL] [EXT-CAM]
- **Duration:** 4–5s
- **Camera:** From a close insert of hands on a document, the camera eases back and tilts up to the face.
- **Choreography:** Subject reads, then raises their eyes.
- **Sound:** Paper slide, breath.
- **VFX/lighting:** Soft top light on the page.
- **Cross-library hooks:** CAM-M2 (Tilt Up); CAM-M7 (Slow Pull-Out).
- **Notes:** Shot 271, 11:40.7–11:45.3. Measured: zoom 0.72, tilt -0.30.

### CMV26 — Feet-To-Head Walking Follow
- **Tags:** [SOL] [CIN] [REAL] [EXT-CAM]
- **Duration:** 5–6s
- **Camera:** A low follow beside walking feet that tilts up to the back of the head as the subject stops.
- **Choreography:** Subject walks, slows and halts, looking toward something off-screen.
- **Sound:** Wet footsteps, rain.
- **VFX/lighting:** Grey rain light, mist on distant structures.
- **Cross-library hooks:** CAM-M4 (Side Follow); CAM-M2 (Tilt Up).
- **Notes:** Shot 277, 11:58.0–12:03.6. Measured: tilt -0.22, low shake.

### CMV27 — Push With A Background Arrival
- **Tags:** [SOL] [CIN] [SCIFI] [EXT-CAM]
- **Duration:** 7–8s
- **Camera:** A very slow push in on a seated figure while a giant machine rises into view in the window behind them.
- **Choreography:** Subject doesn't react; the background does the storytelling.
- **Sound:** Low mechanical groan, glass vibration.
- **VFX/lighting:** Fog lit orange behind cold glass.
- **Cross-library hooks:** CAM-M7 (Slow Push-In); CAM-M8 (Environment Reveal).
- **Notes:** Shot 295, 12:50.7–12:58.5. Measured: zoom 1.11, very low shake.

### CMV28 — Phone POV Fall Rush
- **Tags:** [SOL] [AER] [CIN] [STYL] [EXT-CAM] [EXT-POV]
- **Duration:** 6–7s
- **Camera:** A phone-held point of view that rushes forward and tilts as the holder drops from a height toward the street.
- **Choreography:** Holder steps off; the city floods the frame.
- **Sound:** Wind roar, phone mic clipping.
- **VFX/lighting:** Vertical 9:16 framing, harsh sun.
- **Cross-library hooks:** CAM-M5 (Crane Dive); CAM-M7 (Dolly Rush).
- **Notes:** Shot 320, 14:16.0–14:22.7 (vertical section). Measured: zoom 7.4, tilt -0.35, shake 4.8.

### CMV29 — Selfie-Stick Reveal
- **Tags:** [SOL] [CIN] [REAL] [EXT-CAM] [EXT-POV]
- **Duration:** 7–8s
- **Camera:** An arm-length selfie camera that starts on a view of sea and sky and swings round to the holder's face.
- **Choreography:** The holder extends the stick out a window, then turns it back to themselves.
- **Sound:** Wind, waves, a laugh.
- **VFX/lighting:** Vertical framing, bright daylight.
- **Cross-library hooks:** CAM-M2 (180° Pan).
- **Notes:** Shot 355, 16:16.0–16:24.0 (vertical section). Measured: zoom 0.90, tilt -0.13.

### CMV30 — Wide Arc Around A Pair
- **Tags:** [SOL] [CIN] [STYL] [EXT-CAM] [EXT-HANDHELD]
- **Duration:** 9–10s
- **Camera:** A low camera that pulls back and arcs right around two small figures in a field until the wide landscape opens up.
- **Choreography:** The pair stay grounded; one turns its head to follow the camera.
- **Sound:** Grass in wind.
- **VFX/lighting:** Warm side light across dry grass.
- **Cross-library hooks:** CAM-M3 (Arc Right); CAM-M8 (Environment Reveal).
- **Notes:** Shot 411, 19:20.7–19:30.3. Measured: zoom 0.46, pan 1.58 widths, low parallax read (likely an arc), roll 7°.

### CMV31 — Orbit From Face To Back
- **Tags:** [SOL] [CIN] [REAL] [EXT-CAM]
- **Duration:** 8–9s
- **Camera:** An orbit left around a reclining subject, from a front three-quarter view to their back as they look out over the landscape.
- **Choreography:** Subject rises and walks a few steps toward the view.
- **Sound:** Wind, distant birds.
- **VFX/lighting:** Clear mountain light.
- **Cross-library hooks:** CAM-M3 (Orbit Left); CAM-M3 (Half Orbit).
- **Notes:** Shot 414, 19:40.4–19:49.2. Measured: pan -0.50, tilt -0.29, roll 9°.

### CMV32 — Wide Truck As The Ground Erupts
- **Tags:** [SOL] [CIN] [MYTH] [EXT-CAM]
- **Duration:** 5–6s
- **Camera:** A wide shot that slowly pulls back while trucking right as a huge creature bursts out of a hillside.
- **Choreography:** The creature arches up out of the earth and rears.
- **Sound:** Ground cracking, a deep bellow.
- **VFX/lighting:** Dirt plumes, overcast valley light.
- **Cross-library hooks:** CAM-M1 (Truck Right); CAM-M7 (Slow Pull-Out).
- **Notes:** Shot 418, 20:04.2–20:09.9. Measured: zoom 0.86, pan 1.13, parallax 3.6.

### CMV33 — Aerial Valley Retreat
- **Tags:** [AER] [CIN] [REAL] [EXT-CAM]
- **Duration:** 5–6s
- **Camera:** A high aerial looking down over a winding river valley that rises and pulls back, tilting down toward a top-down view.
- **Choreography:** A dust trail moves across the valley floor.
- **Sound:** High wind.
- **VFX/lighting:** Soft overcast, long river highlights.
- **Cross-library hooks:** CAM-M5 (Aerial Ascension); CAM-M5 (Top-Down Retreat).
- **Notes:** Shot 420, 20:13.3–20:18.9. Measured: zoom 0.49, tilt 0.27.

### CMV34 — Ground-Level Feet Follow
- **Tags:** [SOL] [SNOW] [CIN] [STYL] [EXT-CAM]
- **Duration:** 2–3s
- **Camera:** A camera skimming just above the ice following running feet, rising a little as the stride lengthens.
- **Choreography:** Subject sprints; each footfall throws ice spray.
- **Sound:** Ice crunch, skid, breath.
- **VFX/lighting:** Strong motion blur on the ground plane.
- **Cross-library hooks:** CAM-M4 (Follow Shot); CAM-M5 (Low Crane Rise).
- **Notes:** Shot 435, 21:22.9–21:25.6. Measured: parallax 10.9 (fast ground travel), tilt -0.19.

### CMV35 — Close-To-Wide Rapid Pull
- **Tags:** [SOL] [SNOW] [CIN] [STYL] [EXT-CAM]
- **Duration:** 2s
- **Camera:** From a close-up under a cap brim, the camera snaps back and drops to a wide low angle as the subject skids into a stance.
- **Choreography:** Subject lunges and slides into a wide low guard, blade out.
- **Sound:** Skid hiss, blade ring.
- **VFX/lighting:** Silver overcast, spray off the ice.
- **Cross-library hooks:** CAM-M7 (Rapid Pull-Out); CAM-M5 (Crane Down).
- **Notes:** Shot 441, 21:46.3–21:48.2. Measured: zoom 0.34, tilt 0.19.

### CMV36 — Whip Pan To The Strike
- **Tags:** [1v1] [CUT] [CIN] [STYL] [EXT-CAM]
- **Duration:** 1.5s
- **Camera:** A whip pan left that smears across the ice and lands on the moment the blade connects.
- **Choreography:** Subject dashes across frame and strikes the target at the end of the pan.
- **Sound:** Whoosh into a sharp impact.
- **VFX/lighting:** Light streak along the blade's path.
- **Cross-library hooks:** CAM-M7 (Whip Pan Left).
- **Notes:** Shot 442, 21:48.2–21:49.7. Measured: pan -0.86 widths in 1.5 s, very high shake (motion blur).

### CMV37 — Low Macro Pull-Back
- **Tags:** [SOL] [CIN] [STYL] [EXT-CAM]
- **Duration:** 4–5s
- **Camera:** A macro shot at surface level that slowly pulls back over coins bouncing on ice until a foot steps into frame.
- **Choreography:** Coins rain down and roll; a sneaker lands among them.
- **Sound:** Metallic clinks, then a footstep.
- **VFX/lighting:** Coloured light pillars reflecting on the wet surface.
- **Cross-library hooks:** CAM-M7 (Slow Pull-Out); CAM-M8 (Reveal Pull).
- **Notes:** Shot 450, 22:03.2–22:08.0. Measured: zoom 0.85, almost no shake.

### CMV38 — Long Low Creep Over A Ridge
- **Tags:** [SNOW] [CIN] [STYL] [EXT-CAM]
- **Duration:** 10–11s
- **Camera:** A long, very slow push low over a snow ridge toward a distant mountain until something small and soft rises into the lens.
- **Choreography:** No subject until the last beat, when a creature pops up close to the lens.
- **Sound:** Wind over snow, then a soft squeak.
- **VFX/lighting:** Flat bright snow light, shallow focus at the end.
- **Cross-library hooks:** CAM-M7 (Slow Push-In); CAM-M8 (Subject Reveal).
- **Notes:** Shot 453, 22:15.9–22:26.6. Measured: zoom 1.48, low pan and tilt.

### CMV39 — Aerial Pursuit To A Product Close-Up
- **Tags:** [STREET] [CIN] [STYL] [EXT-CAM]
- **Duration:** 12–13s
- **Camera:** A high aerial that chases a car's dust trail across open plains, panning right and tilting up as it pushes in, ending on a hero close-up of an object.
- **Choreography:** The car crosses the frame at speed; the final beat is a static hero object.
- **Sound:** Distant engine, wind, a final hush.
- **VFX/lighting:** Golden plains, long shadows.
- **Cross-library hooks:** CAM-M6 (Flyover); CAM-M4 (Auto Follow).
- **Notes:** Shot 456, 22:33.8–22:46.5. Measured: zoom 1.69, pan 0.50, tilt -0.28, roll 8°.

## Totals
39 atomic · 4 signatures · 0 storyboards · 1 references
