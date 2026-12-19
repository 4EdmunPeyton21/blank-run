# Winter Hacks rules (WeMakeDevs x AWS Builder Center)

Read on 2026-12-19. Sources:
- Event page (overview, brief, judging, FAQ): https://www.wemakedevs.org/aws/winter
- Rules (page says "Last updated December 16, 2026"): https://www.wemakedevs.org/aws/winter/rules (identical tour-wide rulebook at https://www.wemakedevs.org/aws/rules)
- Judges: https://www.wemakedevs.org/aws/winter/judges (no names in the static HTML I fetched; UNCONFIRMED who they are)
- Contact: contact@wemakedevs.org

The submission form itself is NOT visible without signing in or checking in. Its fields are UNCONFIRMED. The rules only say "submit on your hackathon's own submission form". Credits request form: https://www.wemakedevs.org/forms/winter-hacks-credits-request

## Direct answers

| Question | Answer |
|---|---|
| Must AI-assisted coding be disclosed? | Yes. "You can use AI coding tools. List the ones you used in your writeup." (Rules, section 03). Allowed, but list every tool. |
| Must the repo be public? | Yes. "A submission is three things: a public repository, a demo video of up to three minutes, and a short writeup" (section 04). |
| Any license requirement? | None stated for your own repo. Only: "Anything you did not write needs a credit and a licence that allows you to use it." Past winners use MIT, AGPL-3.0, or no license (see winners.md), so a license file is not evidently scored. |
| Writeup format? | Only content is specified: "a short writeup covering the problem, the build, and where AWS fits". Length, venue (form field vs README vs Builder Center blog) and template are UNCONFIRMED. Past winners all had a long README plus an AWS Builder Center blog post; the blog was not stated as required on the Winter rules pages. |
| Video length/format? | Must be on YouTube, public or unlisted, "under three minutes" (event page: "under three minutes"; rules: "up to three minutes"). Open the link in a signed-out browser before submitting. Must show AWS ("your demo video has to show it. Naming AWS in the writeup alone is not enough"). Recorded, no live demo. Resolution, captions, narration: no rules. |
| Student eligibility? | University student in India, 18+. Needs a WeMakeDevs account and an AWS Builder Center profile with university enrollment verified (SheerID-run). Verification is mandatory but can be done before OR after submitting. Each team member must qualify individually and register with their own account (a captain cannot register others). Staff/judges/WeMakeDevs/AWS employees may enter but cannot win prizes. Full-time-student status vs part-time/distance: UNCONFIRMED. |
| Deadline timezone? | IST (Indian Standard Time, UTC+5:30). Starts Thu Dec 17 at 8 AM IST. "Submissions close at midnight on Sunday, December 20" and "the form closes at midnight IST". Ambiguous whether that is 23:59 Dec 20 or 00:00 Dec 21: treat it as 23:59 IST Dec 20 and submit hours early. Rules: "Deadlines are strict... the form closes". |

## Hard requirements
1. Check in for Winter Hacks (tour registration covers all events; you still check in per hackathon).
2. Team of 1 to 4; one submission per team; one team per person.
3. Project built inside the window (Dec 17, 8 AM IST to the deadline). Learning and planning beforehand are fine.
4. Must use AWS (open-source tool such as Strands Agents, SAM CLI, LocalStack, or AWS cloud services, or both). "Using an AWS open-source project or AWS services is mandatory to win a prize." Local builds and deployed builds are scored equally.
5. Submission = public GitHub-style repo + YouTube video under 3 min that shows AWS + short writeup (problem, build, where AWS fits), listing AI tools used.
6. Judges see only what you submit. A feature that exists only in the writeup, or is not in the video, does not count.
7. Theme: winter and the festive season (help someone through winter, or make a seasonal celebration more fun).
8. Open-source libraries, public APIs, boilerplate and templates are allowed, but only what you add during the event is judged.
9. You keep IP ownership; you grant WeMakeDevs and AWS the right to show the project and name the team.

## Disqualification risks (explicit in the rules)
- Starting before the clock: "If you began the project before the hackathon opened, it does not qualify, even if you rewrote it." Create the repo AFTER Dec 17 8 AM IST. Do not reuse an existing repo or fork a pre-built project.
- "A repository whose history does not match the event dates disqualifies the whole team." Commits dated before the start, a big single code dump, or a history rewritten to hide dates are risks. Make real commits through the window.
- Copying someone else's work or passing off old work as new: whole-team disqualification.
- Faking student status: disqualification plus possible permanent ban from WeMakeDevs events.
- Late submission: form closes at the deadline, no exceptions.
- Video not publicly reachable (private link, not checked signed-out): effectively not scored.
- Code of Conduct breach (harassment, cheating, abuse): removal, no appeal.
- Unlicensed third-party code or assets without credit.
- Teammate who is not an eligible, registered student: each member must qualify on their own (consequence for the team is UNCONFIRMED; treat it as a risk).

## Soft risks (not stated as disqualifying, but cost points)
- AWS not visibly shown in the video: judging criteria "Built on AWS" and "demo video ... where AWS fits".
- Video over 3:00. Some past winners ran slightly over (see winners.md), so enforcement is UNCONFIRMED. Do not rely on that.
- Not working end to end: "One feature that runs beats five that almost do."

## Judging criteria (event page)
1. Idea and impact: who it's for and why they'd use it this season.
2. Built on AWS.
3. Design and usability: could someone outside the team use it.
4. Execution: does it work (not perfect, working).
5. Demo video: what it does, who it is for, where AWS fits.
"We judge what you built, not what you spent."

## Prizes and fast-track (for context)
- 8 prizes in AWS credits: $3,000 (1st) and $1,000 x 7 (2nd-8th). Certificates for everyone who submits.
- Fast-track Amazon interview for up to 10 students from top projects. Pre-final year (graduating 2028) and final year (graduating 2027) only. Separate decision from prizes (winning is neither required nor enough). Student status must be verified, and registration plus Builder Center profile details must be correct. Your project and personal information may be shared with Amazon's recruiters. Terms: rules section 08.
- Builder Center profile should have a picture and bio (asked, for badges; not stated as required to win).

## Not found (UNCONFIRMED)
- Submission form fields and any extra required fields (e.g. team member list, AWS account ID, deployed URL).
- Whether a deployed live URL is required (not required per rules: local projects are scored equally; every past winner had a live URL anyway).
- Whether a Builder Center blog post is required or scored for Winter Hacks.
- Judge names, scoring weights, tie-break rules, announcement date.
