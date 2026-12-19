# Demo video script (target 2:30, hard limit 3:00)

Draft for the team to record. Judges see only the video, so every beat must be visible on screen. Do not read numbers that are not on screen. The AWS beat is the team's; the lines there are placeholders.

Reset first: stop and run `python demo.py`, or click "Restart demo". The page then shows the exact start state.

| Time | Voice | On screen |
| --- | --- | --- |
| 0:00-0:20 | "Every winter, volunteers collect blankets and jackets for night shelters. Two things go wrong: two volunteers go for the same bundle, and a shelter's need changes while a van is already on the road. Blanket Run is a dispatch board for exactly that." | Title and the stock bar at the top of the board |
| 0:20-0:50 | "Three collection points show what is on the shelf. Priya's van is already out with ten blankets for Kalindi Gali. Arjun and Meera both want the eight-blanket bundle at Northgate. They claim at the same moment." | Click "Two volunteers, same bundle" |
| 0:50-1:15 | "One of them gets it. The other is told who got it first and which bundle still fits their vehicle. Nobody drives across town for nothing." | The feedback bar, then the claimed bundle |
| 1:15-1:45 | "Now Kalindi Gali tells us it only needs three. The other seven become an offer, and two shelters claim it at once. One wins, and Priya's route updates." | Set need to 3, click "Try both at once", the route list |
| 1:45-2:10 | "Open the checks: every collection point, every vehicle and the van still add up. Fire twenty-four competing claims at once. Some win, most are turned away, and the numbers still add up." | Open "Show the checks", click the fire button, read the message |
| 2:10-2:35 | TEAM: where AWS fits (API Gateway, Lambda, DynamoDB transactions, whatever is actually deployed). Say only what is deployed. | Architecture slide |
| 2:35-2:45 | "Blanket Run. Code is on GitHub." | Repo link |

Notes
- Say "illustrative data" once; the page header says it too.
- Do not claim real-world usage or numbers. Say what the board does.
