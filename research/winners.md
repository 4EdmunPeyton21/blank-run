# Past WeMakeDevs x AWS winners

Read on 2026-12-19. Event pages:
- Winter Hacks overview (lists "past winners"): https://www.wemakedevs.org/aws/winter
- Environmental Hacks (Oct 8-11 2026; tracks incl. Air, Heat and Water, Waste and Energy): https://www.wemakedevs.org/aws/env/projects
- First Commit (Sep 2026; tracks Ship It / Build It / Best UI): https://www.wemakedevs.org/aws/first-commit/projects
- Best blogs: https://www.wemakedevs.org/aws/env/projects/blogs and https://www.wemakedevs.org/aws/first-commit/projects/blogs

Limits of this research (be aware):
- I did NOT watch any video. Video lengths come from YouTube page metadata. "Video structure" below is only what the READMEs and blogs describe, otherwise UNCONFIRMED.
- Judges' scores are not published, so "why it scored well" is my inference from criteria and repos, not fact.
- AWS services come from each winner's own README, not from the event pages.
- Event page "Heat and Water" winner is WristHeat; "Air" winner is The Vayu Project.

Judging criteria were identical across events (idea+impact, built on AWS, design+usability, execution, demo video). Both earlier events said: "A small problem solved well beats a big one solved vaguely" and "One feature that runs beats five that almost do."

## Environmental Hacks winners (Oct 2026)

### The Vayu Project (Air track winner; Rs 2,00,000 + $2,000 credits)
- Repo (MIT): https://github.com/hrsh-kr/the-vayu-project | Live: https://d3lmq1mze2gup3.cloudfront.net | Video: https://youtu.be/Pz4peN0KGp4 (3:12 per YouTube metadata) | Blog: https://builder.aws.com/content/3KZptnsls9p0kveqVHy6FGCWdWP/do-we-walk-to-school-today-one-answer-for-one-place-in-delhis-air-built-on-aws
- Problem/user: a Delhi parent or school deciding "do we walk to school today?"; city AQI apps give one number, not an answer for one place. Gives one card per saved place with nearest monitor, distance, reading age, and what to do.
- AWS (from README): CloudFront, S3, Lambda, API Gateway, DynamoDB, Cognito, Bedrock (Nova Micro) with Guardrail, Polly, Secrets Manager, SSM, IoT Core, EventBridge, CDK. Plus an ESP32 sensor unit and a built air-cleaner prototype.
- Video structure: UNCONFIRMED. README opens on a concrete morning-after-Diwali scenario and supplies a "try it in two minutes" path and recorded real days.
- Why it likely scored well: one named user and one moment; it says when not to trust itself (stale readings give no advice); "code decides, AI only words things" (numbers checked); live link plus a no-login demo with recorded real days; honest limits. AI use was disclosed in README line 24 and a CONTRIBUTIONS.md ("Built solo, with Claude as a coding assistant").

### WristHeat (Heat and Water track winner; Rs 2,00,000 + $2,000 credits)
- Repo (MIT): https://github.com/varad-oss/wristheat | Live: https://vvs0o13cs4.execute-api.ap-south-1.amazonaws.com (public demo at /demo, no sign-in) | Video per README: https://youtu.be/km2n0f3IRJk | Blog: https://builder.aws.com/content/3KYZIqiseHRSfzaBh86upmYBAU1/we-almost-got-bitten-by-a-snake-yet-the-hard-part-was-streaming-the-heart-rate
- Problem/user: heat warnings give everyone the same number; a runner, coach, PE teacher or site supervisor cannot see an individual's heat strain. Galaxy Watch streams heart rate every 5 s, backend estimates strain, alerts wearer and supervisor.
- AWS: API Gateway (HTTP API, also serves dashboard), Lambda, DynamoDB, Step Functions (notify, wait for ack, escalate, wait for recovery, close), EventBridge Scheduler, Polly (en-IN and hi-IN), SNS, Bedrock, Cognito, CloudFront, S3, Secrets Manager, CDK.
- Video: the YouTube page for the README's link is currently titled "AWS x WeMakeDevs Hackathon Winners!" and is 3:56 long. That is probably not the original demo (replaced or wrong link). UNCONFIRMED.
- Why it likely scored well: sourced problem statistics, real hardware, a simulator-backed public demo, an escalation workflow that is a good fit for Step Functions, tests against published golden values, and the AWS service-to-job table. AI disclosed: "Claude (Claude Code) for research, design, the cloud backend, dashboard, simulator, tests and the Wear OS app".

### JunkSnap (Waste and Energy track winner; Rs 2,00,000 + $2,000 credits)
- Repo (AGPL-3.0): https://github.com/Girish-Garg/JunkSnap | Live: https://junksnap.coehemang.dev | Video: https://youtu.be/cdspylgoFm4 (2:54 per YouTube metadata)
- Problem/user: residents photograph waste; the app blurs faces and plates, verifies with stacked models, maps the site to ward, MLA and MP, and drafts a cited complaint letter.
- AWS: EKS Auto Mode, ECR, CloudFront and ALB, S3 and KMS, SQS, DynamoDB, Cognito, Rekognition, Bedrock (Nova Lite judge, letters), Location Service, Amplify.
- Video structure: UNCONFIRMED.
- Why it likely scored well: a full civic flow end to end, privacy-by-design (blurring), a measured model comparison (224 photos), a web app and an Android APK. Claude Code use is mentioned in the README (line 319).

### Runners-up ($1,000 credits each; Env Hacks): video lengths via YouTube metadata
- Dhuaan, "a weather forecast for smoke": https://github.com/VividhDesign/dhuaan , video 2:55, hosted on Amplify (https://main.d300fn6sn0z3go.amplifyapp.com/).
- Teesri Shikayat, "a tripwire for dirty tap water": https://github.com/aryangorde6/teesri-shikayat , video 2:54, Lambda function URL.
- Quench, "refill stations that never run dry": https://github.com/kavyan256/quench , video 2:51 (title says "Serverless Water Control Room").
- ClearSky, "turns paddy straw into income, not smoke": https://github.com/sanskarjoshiii/clearsky , video 3:25.
- Specific AWS services for these four: UNCONFIRMED (not fetched), except hosting hints above.
- Best-blog winners (got AirPods; not necessarily prize winners): Chhaon, Murf guys' heatwave index, SmokeGuard, SuryaSaathi. See the blogs page above.

## First Commit winners (Sep 2026)

### Suraksha (1st, Ship It track; Rs 2,00,000 + $3,000 credits)
- Repo (no license file per GitHub API): https://github.com/harshendram/firstcommit-hack | Live: https://suraksha.d2dqtm6sqego9a.amplifyapp.com | Video: https://youtu.be/XVr34XeXvlE (3:02 per YouTube metadata; titled "Suraksha - First Commit Hackathon Submission (Ship It Track Winners)")
- Problem/user: adult children in another city caring for an ageing parent without surveilling her. Watch plus tablet voice companion that asks the parent first, notifies family only when needed, and enforces spoken privacy rules.
- AWS: Bedrock, DynamoDB single-table memory, Step Functions escalation (Rahul, then Priya, then neighbour, then notify-all), Lambda, EventBridge (per-minute proactive checks), Cedar and a consent guard on every tool call, Transcribe, Polly, Amplify, Cognito, Secrets Manager, KMS, CloudTrail, CDK. Also a Strands-based agent.
- Video structure: UNCONFIRMED. README includes an architecture diagram and "example moments" with AWS mapping.
- Why it likely scored well: sharply defined user and a restraint thesis ("Most days, Suraksha says nothing"); real agent tool use and policy enforcement; hardware; architecture diagram and a build story in the repo.

### Beacon Night Shift (2nd, Build It track; Rs 1,50,000 + $2,000 credits)
- Repo (MIT): https://github.com/Prashant-thakur77/Beacon | Live: https://6die6lduac6ipxkeg73nxsuvpu0yzkim.lambda-url.us-east-1.on.aws/
- Problem/user: on-call engineer at 3 AM. Agent finds the CloudTrail change behind an alarm, proves it against a golden snapshot, proposes one allowlisted fix, applies it only after the spoken approval, verifies with CloudWatch, and can later auto-fix repeats.
- AWS: Lambda, CloudTrail, CloudWatch, Step Functions, EventBridge, Bedrock, Polly, Transcribe, CloudFront, Strands, ECS/Fargate, CloudFormation/SAM, WAF.
- Video: the README's 4:48 film is for a different (AssemblyAI) hackathon, so the AWS submission's video length is UNCONFIRMED. README has a "Judge this in 90 seconds" section with and without a microphone.
- Why it likely scored well: a concrete scenario with a safety design (human voice approval gates write access), strong judge path, CI, a local no-AWS run mode, and a business case doc.

### CampusEvac (3rd, Best UI; Rs 1,00,000 + $1,000 credits)
- Repo: https://github.com/AfreenInnovates/campus | Live (Amplify): https://main.d3skpx6qxc85hh.amplifyapp.com/ . Details and video: UNCONFIRMED (not fetched).

### First Commit runners-up ($1,000 credits each)
Magpie (AI-native finance workspace, same team as ClearSky), FreshTrace (S3 static site), Expressive captions (Lambda URL), Factcade (AI operations copilot for factories, Amplify). Details UNCONFIRMED.

## Pattern summary (one page)

1. The prizes went to specific people and moments, not categories. Examples: a Delhi parent deciding on school at 8 AM, a coach with a group on a hot run, an on-call engineer at 3 AM, a daughter far from her mother. This matches the criterion "tell us who it's for and why they'd use it this season". For Winter Hacks the equivalent is one named person and one winter moment.
2. Working and deployed with a link a judge can open without setup: every winner had a live URL (Amplify, CloudFront, API Gateway or Lambda URL), and several had a no-login demo or simulated data (Vayu's "Try without login", WristHeat's /demo). The rules say local builds score equally, but every winner still shipped a live link. Judges "see only what you submit".
3. AWS used for real jobs, with a service-to-job table in the README. Common choices: Lambda, API Gateway, DynamoDB, Step Functions (escalation or workflow), EventBridge (schedules), Bedrock (Nova models), Polly, Cognito, CloudFront or Amplify hosting, CDK or SAM for infrastructure. Winter's own idea list suggests EventBridge, Lambda, DynamoDB, SNS, Amplify, Step Functions, Cognito, Transcribe, Strands Agents.
4. Agentic or AI features were guarded: "code decides, AI only words" (Vayu), allowlisted single fix with voice approval (Beacon), consent enforced on every tool call (Suraksha), blurring and model benchmarking (JunkSnap). Trust and safety thinking reads as maturity.
5. Honest limits: they say what the project is not (not a medical device, not an emergency service, an estimate is labelled as an estimate).
6. Hardware or physical element appeared in 3 of 5 winners (watch, ESP32 sensor, Galaxy Watch). Not required, but it differentiates.
7. Vayu, WristHeat and JunkSnap openly named Claude Code in their READMEs (Suraksha and Beacon: no mention found in the README text I scanned, UNCONFIRMED elsewhere). Disclosure is required by the rules and clearly did not hurt.
8. Documentation was heavy: long README with problem, who it's for, architecture diagram, "try it in two minutes", AWS services table, plus an AWS Builder Center blog post. The blog was not stated as required for Winter Hacks, but the "Best blogs" got AirPods in Env Hacks.
9. Video: the checked ones ran 2:51 to 3:25 (Vayu 3:12, JunkSnap 2:54, Dhuaan 2:55, Teesri Shikayat 2:54, Quench 2:51, Suraksha 3:02, ClearSky 3:25). Several were slightly over 3:00 and still placed, but the rule says under three minutes, so aim for about 2:30 to 2:50. Video structure of winners: UNCONFIRMED (not watched). Following the criteria, it should show who it is for, the working product, and where AWS fits.
10. Scale of work is a few days with 1 to 4 people. Several repos were created on or after the start day, but Suraksha's and Beacon's GitHub creation dates (2026-09-20) are for First Commit, whose window dates I did not check. UNCONFIRMED whether that is within that event's window.
