# 06 Scenario planning

Scenario planning and game theory by your AI in a project (Release 10). Folder 06-scenario-planning: PROMPT.txt with the options, futures and scores, and the answer worked by hand.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 06-01

**Do:** Set up: Projects › New project from a template (any EA project template): 'Protea claims (06 scenarios)'.

**Should happen:** The project opens.

## 06-02

**Do:** Give your AI the text of 06-scenario-planning\PROMPT.txt.

**Test data:** 06-scenario-planning\PROMPT.txt

**Should happen:** It follows how_to_run_scenario_planning; each step shown and saved only after your yes.

## 06-03

**Do:** Let it finish the study.

**Should happen:** C has the best worst case (6) and the least regret (1); B the best average (6.7); A is never best. EA Explorer's working is shown.

## 06-04

**Do:** Project › Scenario planning tab.

**Should happen:** The study is shown read only, with the options, futures, scores, signposts and the result.

## 06-05

**Do:** Ask the AI to mark a signpost: 'the share of claims with video has doubled'.

**Should happen:** sp_mark_signposts records it; the tab shows it.

## 06-06

**Do:** Ask the AI to discard a draft study it started.

**Should happen:** Discarded; finished studies are kept.

## 06-07

**Do:** Clean up: the project 'Protea claims (06 scenarios)' › About › Back up and restore › Move to the archive (its studies go with it).

**Should happen:** The project is no longer listed.
