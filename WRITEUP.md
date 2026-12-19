# Blanket Run: writeup draft

Draft of the feature parts. The AWS section and the final AI-tools list are for the team to complete. Every statement here describes what the code does when run locally; nothing is claimed as tested or deployed by the team yet.

## Problem
In winter, volunteers collect donated blankets and jackets and carry them to night shelters. A coordinator has to know what each collection point holds, what each shelter needs, and which pickups are already taken. Two things make that hard to keep accurate: two volunteers can go for the same bundle, and a shelter's need can change while a van is already on the road. (We did not find a published source measuring how often either happens, so this is the problem we designed for, not a statistic.)

## Who it is for
The volunteers who pick up and deliver, and the coordinators and shelter staff who need to trust one shared board.

## What it does
- Collection points show their stock and their open bundles of blankets and jackets.
- A volunteer claims a bundle. If two claim at once, one is confirmed; the other is told who got it first and which open bundle still fits their vehicle.
- When a shelter lowers its request mid-route, the surplus becomes an offer to the other shelters. One shelter wins it, and the volunteer's route updates.
- A check bar confirms that every item is accounted for: each point's donations equal what is on the shelf plus what is claimed, each vehicle's load matches its pickups, and the van's load equals its stops plus what is unassigned.
- A stress button fires every volunteer's claim for every open bundle at the same moment; the checks stay green.

## How the consistency works
Each claim is one DynamoDB `TransactWriteItems` with conditional updates (bundle has no winner, point has the stock, vehicle has room; or offer unclaimed, shelter still needs it, van still has surplus). If any condition fails nothing changes. A repeat claim by the winner returns the original confirmation. Each change also appends a ledger entry inside the same transaction. The board reads one consistent snapshot with `TransactGetItems`.

## Built with
Python, DynamoDB (DynamoDB Local for the local demo), plain HTML and JavaScript.

<!-- TEAMMATES: AWS section: which AWS services are deployed and what each does -->

## AI tools used
- Claude Code (Anthropic), used for research, code, and documentation drafts for the collection-point, ledger and board features.
- <!-- TEAMMATES: add any other AI tools used by anyone on the team -->

## Limitations
Invented data; one delivery run; fixed set of collection points; ledger order across items is approximate; the web app is wired to the local server only. See the README.
