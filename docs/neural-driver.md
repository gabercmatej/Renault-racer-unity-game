# The neural driver

[← Back to the README](../README.md)

The goal was to learn how fast the circuit can be driven with the game's physics unchanged. A small neural network was one of several methods tried. All of it ran offline, and none of it touched the competition.

## The simulator

Training inside a browser would have been far too slow, so the game's original gameplay code was compiled into a .NET console program, with a thin stand-in for the parts of Unity it uses. One thread simulates about 925,000 steps per second, or roughly 300 laps.

To check that it behaves like the game, six laps were recorded in both the simulator and a local WebGL build. The recordings were identical, byte for byte, at every step.

## What the network sees and does

The network has 19 inputs, one hidden layer of 16 tanh units and 3 outputs: 371 weights in total. It runs once per simulation step.

| Observations | Count |
| --- | ---: |
| Speed, position across the road and sideways speed | 3 |
| Car angle, turning rate, current turning limit and drift | 4 |
| How fast the road turns, and its curvature at five points up to 1.2 s ahead | 6 |
| Boost strength and time left | 2 |
| Distance and offset to the next boost | 2 |
| Lap progress and current steering | 2 |

The outputs are steering, brake and handbrake. The game accepts only left, straight or right, so the steering output is turned into rapid taps that average out to the value the network wants.

## Training

1. **Imitation.** Starting from random weights, the network learned to copy 40 laps by a scripted driver that aims at a point ahead on the road. That made it a slow but working driver.
2. **Evolution strategies.** Each generation makes 24 variants of the network: 12 random changes to the weights, each tried in both directions. Every variant drives one lap. The weights then move towards the faster variants, based on their ranking.

The score is the number of steps in the lap, so lower is better. Unfinished laps score worse the earlier they stop, which gives the network something to improve on before it can finish. This is neuroevolution: it needs no gradients through the game and no reward at each step. The code is plain C#, without a machine-learning framework.

| Training time | Laps driven | Best lap |
| ---: | ---: | ---: |
| 1 s | 240 | 49.717&nbsp;s |
| 11 s | 2,160 | 48.567&nbsp;s |
| 28 s | 5,760 | 48.000&nbsp;s |
| 52 s | 10,800 | 46.967&nbsp;s |
| 2 min | 24,720 | 46.833&nbsp;s |
| 92 min | 1,040,880 | **46.816&nbsp;s** |

The whole run took 108 minutes on one thread and drove 1,315,680 laps. Almost everything was learned in the first two minutes; the rest saved a single step of 1/60 s.

## Results

| Driver | Best lap | Method |
| --- | ---: | --- |
| Scripted baseline | 50.599&nbsp;s | Hand-written rules |
| Racing line | 47.849&nbsp;s | Optimised path with a feedback controller |
| **Neural network** | **46.816&nbsp;s** | Imitation, then evolution strategies |
| Direct input search | 45.449&nbsp;s | Beam search and local search over the raw inputs |

Both the network's best lap and the search's best lap were replayed in a local WebGL build. The game accepted them as valid, with the same times, all five boosts and no collisions.

**Reacting or memorising?** The search result is a fixed list of inputs. The network reacts to what it observes. With each action randomly delayed by 0–3 steps (up to 50 ms), it finished 50 of 50 laps, with a median of 47.5 s.

## What the numbers do not say

- **Neither time is the proven limit.** 45.449 s is the best lap found so far. Nothing shows that a faster one is impossible.
- **The network learned this track.** It was trained and tested on the same circuit, and nothing suggests it would drive another one.
- **They are not human times.** The network reacts at every step, 60 times a second.

## The videos

The [watch page](https://renaultracer.netlify.app/watch/) shows both laps, replayed in the real game at normal speed. Only the start and end of the footage were trimmed; the countdown, full lap and result remain.
