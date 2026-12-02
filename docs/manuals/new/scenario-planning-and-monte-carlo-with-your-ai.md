---
title: Scenario planning and Monte Carlo with your AI
summary: How to explore possible futures, the players and their choices, compare options, and test plans, business cases and risks by simulation, with your own AI assistant doing the asking and EA Explorer doing the working.
new: written for the printed guides (R19, owner, 2 Dec 2026)
---

## About this guide

Architecture is about decisions made before the facts are in. Which platform will still be right in five years? Will the regulator move first or the competitor? Will the programme finish by the date the board was promised? A single best guess hides how uncertain the answer is. This guide covers the three tools EA Explorer gives you for decisions like these:

- **Scenario planning and the games**: the possible futures, the players in them and their moves, and which of your options holds up best across them.
- **Scenarios of the model**: copies of the architecture in which what-ifs are tried, compared with today and scored.
- **Monte Carlo simulation**: a plan, a business case or a set of risks run ten thousand times, to say not just what is likely but how likely.

You do all three by talking to your own AI assistant (Claude, ChatGPT, Copilot or any other that speaks MCP, the Model Context Protocol) connected to EA Explorer. The AI asks the questions, drafts the answers from what it knows of your project, and saves them only when you say yes. **The working is always EA Explorer's own code, never the AI's**: every equilibrium, score, percentile and chart is calculated by EA Explorer, the same way every time, and shown so a person can check it. The AI is the interviewer and the writer; it is not the calculator.

It is written for architects and lead architects who run these studies, and for the sponsors and boards who read their results. No mathematics is needed beyond reading a percentage.

## Before you start

You need:

1. **A project.** Studies are kept in a project, with its people, documents and decisions. Any project will do; the **Scenario planning** project type is made for it (see *The project types guide*).
2. **Your AI connected to EA Explorer.** The How do I page *Connect your AI assistant* shows how: a personal token from **System admin › Machine access**, the MCP address, and a line in your assistant's settings. A read-only token can read studies but never save one.
3. **The right role on the project.** Architects, Lead Architects and the project's admins may start and save studies; anyone on the project may read the results.

Every tool that changes something **previews first**. Called without a confirmation, it answers with what it will do and a confirm token; called again with the same request and that token, it does it. The token works once, for the same person, the same tool and the same request, within 30 minutes. In practice you see this as your AI saying "Here is what I will save. Shall I?" and you answering yes.

## Part 1: Scenario planning and the games

The futures, the players and your options.

## What scenario planning is for

Scenario planning does not predict the future. It describes a few futures different enough that a strategy good in all of them is robust, and one good in only one of them is a bet. It answers three questions:

- **What could happen?** The driving forces and the uncertainties that matter most.
- **Who else is moving?** The players (competitors, regulators, suppliers, customers) and what each might do.
- **What should we do?** Your options, scored in each future, with the one that holds up best and the one you would least regret.

## Starting a study

Ask your AI in your own words, for example:

> Start a scenario planning study in the Protea build or buy project. The question is: should we build our own policy platform or buy one, given what might happen in the insurance market over the next five years?

Behind the scenes your AI uses the guided prompt **scenario_planning_wizard** with your project and question. It reads the project's overview, offers the templates and starts a study once you agree.

### The four templates

| Template | What it gives you | When to use it |
| --- | --- | --- |
| **Grid** | Two critical uncertainties, each with two ends, crossed into four futures | The classic. Use it when two uncertainties clearly matter most. |
| **Range** | Three to five futures, from one end of the spectrum to the other | When the futures are better told as a range (pessimistic to optimistic). |
| **Single** | One uncertainty and two or three futures | A quick study of one big question. |
| **Games** | Players and games only, with no futures | When the question is how others will respond, not what the world will do. |

## The nine steps

Your AI works through the steps in order, asking, drafting and saving each part after your yes. You can stop at any step and come back; the study keeps what has been saved.

### Step 1: The question and the template

One question the study answers, written so the answer is a decision. "What will the market do?" is not a decision. "Which platform option should we commit to by June?" is.

### Step 2: The driving forces

The forces that will shape the answer: technology, regulation, customers, competitors, the economy. Each is rated for **impact** (how much it would change the outcome) and **uncertainty** (how unpredictable it is), each from 1 to 5. Your AI drafts them from the project's documents and its own knowledge; you change the ratings, because they are judgements, and yours.

Forces high on impact and low on uncertainty are **trends**: plan for them in every future. Forces high on both are candidates for the next step.

### Step 3: The critical uncertainties

The two (for a grid) or one (for a single) forces that are most uncertain and most important, each with its **two ends**. For Protea Insurance, for example:

- *Regulation of new insurance products*: "slow and prescriptive" at one end, "fast and open" at the other.
- *Customers buying insurance through partners' channels*: "stays rare" at one end, "becomes the norm" at the other.

### Step 4: The futures

Each combination of the ends is a future, with a name people will remember and a short story of how the world got there. The grid above gives four futures, such as *Steady State* (slow regulation, few partner sales), *Open Market* (fast regulation, partner sales the norm), and two in between. Give each a probability if you can; the study works without one.

### Step 5: The signposts

For each future, the early signs that it is arriving: a draft regulation published, a competitor's launch, a survey result. Signposts turn the study into a watch list. Later, **mark the signposts** you see, and the study shows which future the world is moving towards.

### Step 6: The players

Everyone whose choices change your outcome, with what each wants and the moves each can make. For Protea: Protea itself, a large competitor, a platform vendor, the regulator.

### Step 7: The games

A game is two players and their moves, with what each gets from each combination. There are two kinds:

- **At once**: both choose without knowing the other's choice (both decide whether to launch a new product range this year). It is entered as a **payoff table**: for each pair of moves, what each player gets.
- **In turn**: one moves, the other sees it and responds (the competitor launches, then you decide whether to follow). It is entered as a **tree**: each move, the response to it, and the payoffs at the ends.

Payoffs are scores you agree, not money: 0 to 10 is enough. What matters is the order (which outcome each player prefers), not the exact numbers.

### Step 8: The options and their scores

Your options (build, buy) and a score for each in each future: how well the option does if that future comes. Your AI drafts the scores with its reasons; you set them.

### Step 9: Work it out and finish

When the parts are in, ask your AI to **work it out**. EA Explorer calculates, and shows its working:

| Result | What it tells you |
| --- | --- |
| **Best replies** | For each move of one player, the other's best response |
| **Dominant options** | A move that is best whatever the other does, if there is one |
| **Nash equilibria** | The pairs of moves where neither player would change their mind on their own: the likely stable outcomes |
| **Mixed strategies** | Where no stable pair exists, how often each player should choose each move |
| **Backward induction** | For a game in turn, what each player does at each point, worked back from the end |
| **Most robust option** | The option with the best worst case across the futures |
| **Least regret** | The option you would regret least, whichever future comes |

The most robust and the least-regret option are often the same; when they differ, that difference is the conversation the board needs to have.

Then **finish** the study with your recommendation, in your words. A finished study is kept as it is; to change it, start a new version.

## Reading the results

The study is on the project's **Scenario planning** tab (`/#/projects/<id>/planning`), read only: the question, the forces with their ratings, the futures and their signposts, the players, each game's table or tree with its equilibria marked, the options scored in each future, and the recommendation. Every number shows where it came from.

Read it in this order:

1. **The futures.** Are they different enough? If every option scores much the same in all of them, the uncertainties chosen were not the ones that matter.
2. **The options across the futures.** An option that wins in one future and fails in the others is a bet. Say so.
3. **The games.** If the equilibrium of a game is bad for you (both sides launch, both lose money), the study has found a trap. Look for a move that changes the game: a partnership, a commitment, a standard.
4. **The signposts.** Agree who watches them, and when the study is looked at again.

## Re-running, versions and discarding

Studies are versioned. To change a finished study, ask your AI to start a new version: it copies the last version, you change what has changed (a new force, a re-scored option), and you work it out again. Both versions stay, so you can show how the thinking moved. A study that was a false start can be **discarded** while it is still a draft.

## A worked example: Protea's policy platform

The laptop installation's **Protea build or buy (sample)** project has a finished study, in two versions, to open and follow. Its outline (the scores and ratings here are illustrative):

1. **The question**: build our own policy platform or buy one, decided before the current Policy Administration System's support ends.
2. **Forces** (impact, uncertainty): cloud costs falling (4, 2: a trend), regulation of new products (5, 5), partner channels (4, 4), skills shortage (3, 2: a trend), interest rates (2, 4).
3. **Critical uncertainties**: regulation and partner channels, crossed into four futures.
4. **Signposts**: the regulator's consultation on new product rules; the share of new policies sold through partners passing a level.
5. **Players and a game at once**: Protea and its largest competitor, each choosing *launch a new product range this year* or *wait*. Both launching is the only equilibrium, with a poor payoff for both: a trap worth naming.
6. **Options scored**: *build* scores well only where regulation is slow and products change little; *buy* is good in the open futures and acceptable in the others.
7. **Worked out**: *buy* is the most robust and the least-regret option.
8. **Recommendation**: buy, with a contract that keeps the product rules in Protea's hands; watch the regulator's consultation.

The second version re-scores the options after a vendor's price rise: *buy* still holds, by less. Part 2 models both options in the architecture, and Part 3 tests the plan and business case.

## Part 2: Scenarios of the model

What each option does to the architecture.

Scenario planning decides between strategies. **Scenarios of the model** show what each strategy does to the architecture: which applications go, which capabilities are covered, what it costs to run.

## Making and changing a scenario

Ask your AI, for example:

> In the Protea build or buy project, make two scenarios from the current state: "A: build" and "B: buy". In A, replace the Policy Administration System with an in-house Protea Policy Platform. In B, replace it with a bought Policy Suite and retire the Underwriting Rules Engine.

Your AI uses the guided prompt **plan_scenarios** and these tools:

| Tool | What it does |
| --- | --- |
| `make_scenario` | A new scenario model: a separate copy, or a child of the baseline that can merge back. The baseline is tagged first ("Before scenario ..."), and the project's people get their roles on the new model. |
| `apply_what_ifs` | What-ifs in a scenario: **retire** an element (with its relationships), **retire and replace** it (its relationships move to the replacement where the metamodel allows; those it does not allow are listed), **add** an element with its relationships, **change** an element's name, description or values. |
| `scenario_overview` | The baseline and every scenario: their figures, what each adds, changes and retires, the capabilities touched, and a suggested score. |
| `compare_scenario` | One scenario against the baseline in full: every element and relationship changed. |
| `record_scenario_assessment` | Keep the assessment, as a Word document and, if you wish, a governance decision for approval. |

What-ifs are kept as **your own uncommitted changes** in the scenario model: only you see them until you commit them, and you can throw them away from the model's **Changes** tab. You can also make changes by hand on screen in the scenario model; the comparison sees them the same way.

## The figures and the suggested score

For each model, EA Explorer works out: entities and applications; capabilities and how many are **covered** (related to anything in the business, application, technology or data domains); total annual cost; technology past or within 12 months of end of life; applications marked Eliminate and orphans; and **risks** (end-of-life technology plus capabilities not covered). Each is worked out as you see the model, your uncommitted what-ifs included.

The **suggested score** runs from 0 to 10, where 5 means no better and no worse than the baseline. It moves with cost, risks, capabilities covered and the number of applications, and lists its reasons. It is a starting point: you give the score that is kept.

## Recording the assessment

When you have compared them, ask your AI to record the assessment: each scenario's score and notes, the recommendation and the scenario recommended. It is numbered (SCN-001 and on), kept with the figures and comparison as they were at that moment, written as a Word document in the project's repository, and, if you ask, raised as a governance decision for the architecture board. The project's **Scenarios** tab lists every assessment.

In the sample, scenario **A: build** has its what-ifs committed by the Lead Architect; **B: buy** has them still pending, the architect's own uncommitted changes; and **SCN-001 Policy platform: build or buy** scores both, recommends B, and has a governance decision waiting for the board's approval.

## Part 3: Monte Carlo simulation

How likely, not just how much.

## What it answers

A plan with one end date per work package answers "what is the best guess". Monte Carlo answers "how likely is it". It runs the plan or calculation thousands of times, each time drawing every uncertain number from its range, and counts how the outcomes fall. In architecture that matters wherever several uncertain numbers combine in one decision:

| Question | A single estimate says | Monte Carlo says |
| --- | --- | --- |
| When will the target be in place? | The last work package's end date | "70% likely by Q3 2028; 90% by Q1 2029", and which work packages drive the delay |
| Does the business case hold? | One total cost, one benefit | The range of net value, the chance it is positive, and the cost lines that matter most |
| How much does our risk add up to? | A heat map of likelihood times impact | The chance the year's losses pass an amount ("1 in 10 of more than R5m"), and the risks that drive it |
| Which option is best across the futures? | Scenario planning's scores | The chance each option beats the others, in each future and across them |

Where it does **not** help: questions of structure (what depends on what, the gaps, the target), which the model answers itself; and numbers nobody can give a range for. A made-up range gives confident nonsense, so every input should come from the person who owns the number.

## The four kinds of study

| Kind | Its inputs | Its result |
| --- | --- | --- |
| **Roadmap** | Work packages with a range of duration, and the dependencies the model already has (each starts when all before it end) | The chance of finishing by a date; P10 to P90 end dates; which work packages are most often on the critical path |
| **Business case** | Cost and benefit lines, each a range, over a number of years | The range of net value; the chance it is positive; the lines that matter most |
| **Risk** | The risk assessments, each a chance in the year and a range of loss | The losses added up; the chance of passing an amount; the risks that drive it, before and after controls |
| **Scenarios** | An option's score in each future, as a range | The chance each option is best, in each future and across the futures |

A study **starts from the model**: a roadmap study from the work packages' dates, a risk study from the risk register's likelihood and impact, so nothing is typed twice. The study keeps its own inputs; **the model is never changed**, and several studies can differ (the supplier's estimates against your own).

## Ranges, shapes and groups

Every uncertain number is three numbers: **low**, **most likely** and **high**. Three shapes are offered:

- **PERT** (the default): most of the weight near the most likely value, tailing off to low and high. Good for durations and costs.
- **Triangular**: straight lines from low to most likely to high. More weight in the tails than PERT; use it when you trust the most likely value less.
- **Event**: yes or no, with a chance. A risk happening in the year; a regulator's delay. Its amount, if it happens, is itself a range.

Inputs are independent unless you say otherwise. Where some numbers really **move together** (the same supplier's work packages slipping together, costs in the same currency), put them in a named **group** with a strength: **weak**, **medium** or **strong**. The group's inputs are then drawn together. Leaving related inputs independent understates the spread: the result looks more certain than it is.

## The risk scale

The organisation sets once what its risk register's scales mean: what Likelihood 1 to 5 is as a chance in the year, and what Impact 1 to 5 is as a range of loss. The defaults for likelihood are 5%, 15%, 35%, 60% and 85%. A study may override one risk's chance and amount where better numbers are known. Ask your AI to show the risk scale before your first risk study, and agree it with your risk team.

## Running a study with your AI

Ask, for example:

> Run a Monte Carlo study on the roadmap of the Protea build or buy project. Use the work packages in the target model, in weeks. Ask me for ranges where the model has only one date.

Your AI uses the guided prompt **monte_carlo_study** and works through six steps:

1. **The kind** of study (roadmap, business case, risk or scenarios), its currency (one per study, the installation's by default) and its unit of time (days, weeks or months).
2. **The inputs**, drafted from the model, each with where it came from.
3. **The ranges**: low, most likely and high for each; your AI suggests, you correct.
4. **The groups** that move together, and their strength.
5. **The settings**: the number of runs (10,000 by default), and the date or amount you want the chance of.
6. **Run**, and read the result.

The tools behind it are `mc_kinds`, `mc_overview`, `mc_study`, `mc_start`, `mc_save`, `mc_run`, `mc_run_result` and `mc_risk_scale`. You do not need to name them; your AI does. You can also enter or correct ranges yourself on the study's screen, in a table with Low, Likely and High.

## Reading the result

The result is on the project's **Monte Carlo** tab (`/#/projects/<id>/montecarlo/<study>`). Each run is kept with the inputs it used, and a fixed seed means the same inputs always give the same answer.

- **The percentiles.** P10, P50, P80 and P90: 10%, 50%, 80% and 90% of the runs finished by (or cost no more than) that value. **P50 is a coin toss**, not a commitment. Commit to P80 or P90, and say which.
- **The histogram.** How the outcomes fall. A long tail to the right means a small chance of a very bad outcome: name it.
- **The S-curve.** The chance of finishing by each date (or within each amount). Read across from the date you were asked for to see its chance.
- **The tornado.** Which inputs drive the result most, longest bar first. These are where better estimates, or action, pay most. Work on the top three before anything else.

## Reading its confidence honestly

A Monte Carlo result is only as good as its ranges. Three checks before you present one:

1. **Who gave the ranges?** If the AI drafted them and nobody who owns the work checked them, say so.
2. **Are the ranges wide enough?** People give ranges that are too narrow. If the high end of a duration is less than half again the most likely, ask whether that is really the worst credible case.
3. **What moves together?** If the work is mostly one supplier's, and nothing is grouped, the spread is understated.

Then say it plainly: "On the estimates of the delivery leads, there is an 80% chance the platform is live by March 2028. The data migration drives most of the uncertainty."

## Testing a scenario's estimates by Monte Carlo

The three parts of this guide fit together. A scenario planning study chooses an option; scenarios of the model show what the option does to the architecture; Monte Carlo tests whether its plan and its business case hold. The Protea build or buy sample has four Monte Carlo studies to open, one of each kind. Followed through (the figures are illustrative):

1. Scenario planning recommended **buy**.
2. Scenario **B: buy** replaces the Policy Administration System with the Policy Suite and retires the Underwriting Rules Engine; its figures show a lower run cost and fewer applications.
3. A **business case** study on *buy*: implementation cost, licence fees and savings, each a range over five years, the licence fees grouped with the exchange rate (medium). Net value is positive in most runs; the exchange rate tops the tornado.
4. A **roadmap** study on its work packages: P80 some weeks later than the plan's date, driven by the data migration.
5. A **risk** study on the risk register, before and after the controls the project plans.
6. A **scenarios** study: each option's score in each future as a range, giving the chance that *buy* is best across the futures.

The recommendation to the board then carries its evidence: why *buy* (robust across the futures), what it changes (the scenario model and SCN-001), what it is worth (the chance of a positive net value) and when to expect it (the P80 date), with what drives each.

## Deleting a study

A Monte Carlo study is deleted on the project's Monte Carlo tab, by those who may change the project. A scenario planning study in draft is discarded through your AI; a finished one is kept as the record of the decision.

## Questions people ask

**Can the AI make up the numbers?** It drafts them, and says where each came from. Nothing is saved without your yes, and the calculation is never the AI's. Treat its drafts as a first guess to correct.

**Do I need probabilities for the futures?** No. Robustness and least regret need none. If you give probabilities, the scenarios study can weigh the futures by them.

**Why does my result not change when I run it again?** The seed is fixed on purpose, so a result can be reproduced and checked. Change an input and run again to see the effect.

**How many runs are enough?** 10,000 is the default and is enough for P10 to P90. More runs only steady the far tails.

**Can I do this without an AI?** The results tabs and the Monte Carlo inputs table work on screen. The interview, drafting and saving are designed for your AI; the How do I pages show the screen steps.
