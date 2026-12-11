# Competition integrity

[← Back to the README](../README.md)

How the competition handles lap times that come from a browser it doesn't control. This page describes principles only. It leaves out exact limits and operational details on purpose.

## Why a submitted time is only a claim

The game runs on the player's device, and so does the code that measures the lap. Anyone determined enough can change either one, or skip the game and send a request directly. Hiding code or checking values in the browser raises the effort, but a server can't rely on it. It needs facts of its own.

## The life of an attempt

1. **Start.** When a race begins, the page asks the server for a token. It is random, so it can't be guessed, and the server remembers when it was issued. The number of starts is rate-limited.
2. **Drive.** The game runs locally. It credits checkpoints only when the car crosses them, and refuses to finish a lap that jumps along the track.
3. **Finish.** The page sends the time with the token. The server compares the claimed time with how long the attempt really took by its own clock.
4. **Settle.** A token is good for one result. Sending it again with a different time is refused.
5. **Record.** The result goes to the contest platform, which keeps each player's best time. The server also writes to an audit log.

Some checks refuse a request outright. Others accept it and leave a note for a person to review, because wrongly rejecting an honest player also makes a competition unfair.

## Input recordings

For selected laps, the game can also save what the player pressed: steering, brake and handbrake for every 1/60 s step, in a compact binary file. Uploading one needs a separate single-use ticket. The server checks the file's size and whether its length agrees with the lap time.

Recordings are stored out of public reach, under names that don't reveal the player. They are inspected with private offline tools. The whole feature can be switched off on the server, and it never blocks, delays or changes a result.

## Three different questions

| Question | Answered by | How far it goes |
| --- | --- | --- |
| Does this request belong to a started attempt? | The token | Links a result to a start the server saw |
| Is the result consistent? | The server's clock and validation | Catches results that contradict what the server knows |
| Did a person drive it fairly? | Recordings and human review | Supports a judgement, but doesn't prove it |

## What this does not do

- **It does not prove that a person was driving.** A token says that an attempt started, and nothing about who controlled the car.
- **It does not make recordings proof.** They are made in the same browser as the lap time, so they could also be fabricated.
- **It does not re-drive laps on the server.** Running each recording through the same simulation and comparing the result would be a much stronger check, although it still could not tell a person from a bot. The simulator built for the [neural driver](neural-driver.md) shows the gameplay code can run without a browser, but it isn't part of the competition.
