# Renault Racer

**A browser racing game built for a live Renault prize competition in Slovenia: one lap, a public leaderboard, and real prizes for the fastest drivers.**

[![The yellow Renault 5 leaning into a right-hand corner, with the lap timer, minimap and speedometer on screen](docs/images/corner.jpg)](https://renault-nagradna-dirka.si/)

### [▶ Play the competition](https://renault-nagradna-dirka.si/) · [Try the standalone demo](https://renaultracer.netlify.app/) · [Watch a neural network drive](https://renaultracer.netlify.app/watch/)

<sub>The competition runs 1–31 December 2026 and is in Slovenian. The demo needs no registration.</sub>

The fastest lap wins a year with a Renault 5, so the game had to run well in a phone browser, time every lap fairly and cope with people who would rather edit a number than drive. This repository contains the Unity game. The sections below also cover the private systems around it.

- **The game:** Unity 6 and C#, delivered as WebGL. Custom driving model, road renderer and synthesised motor sound.
- **The competition:** laps played on the website feed a live leaderboard, with server-side checks on submitted results.
- **The experiment:** a 371-weight neural network learned to drive the same gameplay code. Best lap: 46.816 s.

**My part:** the game, its connection to the competition website, the lap-integrity and input-recording layer, and the fastest-lap research. The competition is organised by GA Adriatic d.o.o. and run by SEDEM d.o.o.; the IMS contest platform is an existing system that I connected to, not one I built.

## The competition

[![Competition home page with a yellow Renault 5, the prizes and a button that starts the race](docs/images/website.jpg)](https://renault-nagradna-dirka.si/)

Players drive first and register afterwards. After a first finished lap, they confirm a phone number, answer a short survey and join the leaderboard. They can then race as often as they like, and only their best time counts. Entry is open to Slovenian residents aged 21 or over with a category B driving licence ([rules, in Slovenian](https://renault-nagradna-dirka.si/splosni-pogoji/)).

## The game

| | |
| :---: | :---: |
| ![Start screen with the Renault Racer logo and a yellow start button](docs/images/start.jpg) | ![The car approaching a lightning-bolt boost at 220 km/h](docs/images/boost.jpg) |
| **Start.** Keyboard and touch use the same driving model. | **Boost.** Five pickups lift top speed from 220 to 246 km/h. |
| ![The car braking for a left-hand corner just after the first checkpoint](docs/images/checkpoint.jpg) | ![Results card showing two checkpoint times and a final time of 46.8 seconds](docs/images/results.jpg) |
| **Checkpoint.** Split times show how the lap is going. | **Finish.** Splits, final time and personal best. |

<sub>Start: the production web build. Other frames: a local build with the same gameplay code, driven by the neural network's recorded inputs.</sub>

**Braking is a real decision.** The car accelerates by itself, so the brake is the only way to control speed. Arriving at a corner 20% slower lets the car turn about 40% tighter. Three of the 15 corners cannot be taken well without it.

**The road does not steer for you.** Many pseudo-3D racers rotate the car with the road. Here the car keeps its own heading in the world, so if you do nothing in a corner, you drive straight off. Ask for more grip than the tyres have and the car slides; the handbrake starts a drift on purpose. Grass halves the top speed, and walls cost speed and throw the car off line. → [`CarSimulation.cs`](Assets/Scripts/Vehicle/CarSimulation.cs), [`HandlingProfile.cs`](Assets/Scripts/Vehicle/HandlingProfile.cs)

**Boosts reward the right line.** Each gives 25% more acceleration and a higher top speed for 2.5 seconds, then fades. They don't stack, and they don't make grass any faster. → [`BoostPickupSet.cs`](Assets/Scripts/Race/BoostPickupSet.cs)

## Engineering for the browser

- **The same lap on every device.** Gameplay runs in fixed 1/60 s steps, and lap time is counted in those steps, so frame rate doesn't change the physics. Leaving the tab pauses the race. → [`FixedStepClock.cs`](Assets/Scripts/Core/FixedStepClock.cs), [`RaceSession.cs`](Assets/Scripts/Race/RaceSession.cs)
- **A 3D-looking road from one mesh.** The hilly, 15-corner circuit is rebuilt every frame in preallocated buffers, with no memory allocated per racing frame. → [`RoadRenderer.cs`](Assets/Scripts/Track/RoadRenderer.cs), [`TrackLayout.cs`](Assets/Scripts/Track/TrackLayout.cs)
- **Quality that adapts.** The game estimates the device's power at start. If frames run slow, it lowers resolution, draw distance and scenery, and waits for a quiet straight to do it. → [`QualityDirector.cs`](Assets/Scripts/Core/QualityDirector.cs)
- **Motor sound without recordings.** The electric motor is synthesised when the game starts and follows the car's speed. → [`AudioDirector.cs`](Assets/Scripts/Audio/AudioDirector.cs)
- **Built for phones.** Touch steering, safe-area layout, a rotate-your-phone screen and a memory limit of 384 MB. → [`TouchDriveInput.cs`](Assets/Scripts/Input/TouchDriveInput.cs), [`RotateGate.cs`](Assets/Scripts/UI/RotateGate.cs)

About 50 editor checks cover handling, track geometry, boosts and pausing. There has been no formal performance testing across devices.

## From a lap to the leaderboard

<picture>
  <source media="(max-width: 600px)" srcset="docs/diagrams/architecture-narrow.svg">
  <img src="docs/diagrams/architecture.svg" width="1200" alt="Architecture: the Unity game runs inside the competition page in the player's browser, which is untrusted. The page talks to server-side PHP that issues attempt tokens, checks entries and results, caches the leaderboard and stores input recordings. The IMS contest platform holds entrants and the ranking.">
</picture>

The game runs in a frame on the competition page and tells it when a race starts, finishes or is abandoned. The page passes the lap to PHP on the competition server, which checks it and forwards it to IMS while the page waits. The leaderboard travels the other way through a short-lived cache, so many viewers don't mean many requests to IMS.

## Keeping the competition fair

The game runs on the player's own machine, so any time it reports could have been changed. The server treats that time as a claim to check.

| Question | What helps | What it cannot show |
| --- | --- | --- |
| Did this result come from a started race? | A random token issued at the start, which expires and settles only one result | Who, or what, was driving |
| Is the time plausible? | The server's own clock, plus checks on format, repeats and request rates | That a plausible time was driven honestly |
| What happened during the lap? | A compact recording of steering and braking for selected laps, reviewed privately | Proof: it was recorded in the same browser |

The recording is evidence for a person to review. It never blocks, delays or changes a result. A stronger check would re-drive every lap on the server, which this system does not do, and even that could not tell a person from a bot. More in [Competition integrity](docs/competition-integrity.md).

## Teaching a neural network to drive

How fast can this track be driven? To find out, I compiled the game's own C# gameplay code into a simulator without graphics. It runs about 300 laps per second and, on all six laps compared, matched a local web build step for step. Then I trained a small neural network in it.

<picture>
  <source media="(max-width: 600px)" srcset="docs/diagrams/neural-driver-narrow.svg">
  <img src="docs/diagrams/neural-driver.svg" width="1200" alt="Driving loop: the simulator produces 19 observations, a 371-weight network chooses steering, brake and handbrake, and the simulator advances one step. Training loop: 24 noisy variants each drive a lap, and the weights move towards the faster ones.">
</picture>

The network first imitated a scripted driver, then improved through **evolution strategies**: try small random changes to the weights, drive a lap with each, and move towards the faster ones. It found a 46.816-second lap, collecting all five boosts without hitting anything. Most of the progress came in the first two minutes.

[![Play the video: the neural network's 46.816-second lap](docs/images/video-poster.jpg)](https://renaultracer.netlify.app/watch/)

| Driver | Best lap | How it drives |
| --- | ---: | --- |
| Scripted baseline | 50.599&nbsp;s | Hand-written rules |
| Racing line | 47.849&nbsp;s | Follows an optimised path |
| **Neural network** | **46.816&nbsp;s** | **Decides 60 times a second from what it observes** |
| Direct input search | 45.449&nbsp;s | Replays a fixed sequence of inputs found by search |

The search is faster because it optimises one exact sequence of inputs for one lap. The network reacts, so it still finished 50 out of 50 laps when its actions were randomly delayed by up to 50 ms. Neither time is proven to be the limit. These drivers only ever ran locally and never entered the competition. More in [The neural driver](docs/neural-driver.md).

## What is in this repository

| Part | Status |
| --- | --- |
| Unity game source and standalone web demo | Public, here |
| Competition website, server components, input recording | Live, source private |
| Simulator, neural network and lap search | Offline research, private |

The standalone demo saves personal bests in your browser and has no leaderboard.

### Run it

1. Install **Unity 6000.6.0f1** with **Web Build Support**, and Git.
2. Clone this repository and add the folder in Unity Hub.
3. Open `Assets/Scenes/Main.unity` and press **Play**.

To build for the web, choose **Renault Racer → Build Web — PRODUCTION (Brotli) + size audit**, or run:

```sh
Unity -batchmode -quit -projectPath . -executeMethod RenaultRacer.EditorTools.ProductionBuild.RunFromCommandLine
```

<details>
<summary><b>Controls</b></summary>

| Action | Keyboard | Touch |
| --- | --- | --- |
| Start | Click **ZAČNI** | Tap **ZAČNI** |
| Steer | ← → or A / D | Left or right half of the screen |
| Brake | ↓, S or Space | Brake button |
| Handbrake | Shift | Brake button and steering together |
| Pause | Esc | Pause button |
| Restart | R, or **IGRAJ ZNOVA** after the finish | **IGRAJ ZNOVA** after the finish |

</details>

<details>
<summary><b>Repository map</b></summary>

| Folder | Contents |
| --- | --- |
| [`Assets/Scripts`](Assets/Scripts) | Game code: [`Vehicle`](Assets/Scripts/Vehicle), [`Track`](Assets/Scripts/Track), [`Race`](Assets/Scripts/Race), [`Input`](Assets/Scripts/Input), [`UI`](Assets/Scripts/UI), [`Effects`](Assets/Scripts/Effects), [`Audio`](Assets/Scripts/Audio), [`Core`](Assets/Scripts/Core), [`Web`](Assets/Scripts/Web), [`Editor`](Assets/Scripts/Editor) |
| [`Assets/Art/Resources`](Assets/Art/Resources) | Car, environment, effects and interface artwork |
| [`Assets/ScriptableObjects`](Assets/ScriptableObjects) | Game settings and handling profiles |
| [`site`](site) | Demo website, web player and videos |
| [`docs`](docs) | Screenshots, diagrams and deeper reading |

`com.coplaydev.unity-mcp` in the package list is an editor-only tool and not part of the game.

</details>

## Credits

Built with Unity. Uses the [Montserrat](Assets/Art/Fonts/Montserrat-OFL.txt) font (SIL Open Font License 1.1, modified) and a [Kenney](https://kenney.nl) sound effect (CC0). See [third-party notices](THIRD_PARTY_NOTICES.md).

Renault, the Renault logo and Renault 5 Turbo are trademarks of Renault, and Unity is a trademark of Unity Technologies. This portfolio repository is not an official Renault product and is not endorsed by Renault. No license is granted for the code or artwork unless stated in the notices.
