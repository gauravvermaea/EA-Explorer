# 20 Day-to-day tutorials

Tutorials S-09 (Day-to-day operations from the command line) and S-10 (Day-to-day operations with Jenkins) done by hand, as a new reader does them, on a running installation: the automated test checks that every command, pipeline and field they name is real (D1377); this checks that what they say happens. No test data: each lesson makes what it needs.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 20-01

**Do:** Set up: note whether Jenkins runs (.\eax jenkins status) and what .\eax schedule list shows, so the clean-up can leave both as they are.

**Should happen:** You have both noted.

## 20-02

**Do:** Follow S-09 from its first step to its last on Windows (.\eax ...), doing each step as written; note each step whose words do not match what happens.

**Should happen:** Every step can be done as written and says what happens; Check your work holds; each mismatch is noted with the step's number.

## 20-03

**Do:** Follow S-09's steps 1 to 7 again on Linux: in a copy of the code (./eax.sh ...) and in an installation from the deploy repository (./eax shell, then eax ...).

**Should happen:** The same commands work in both, with the start S-09's Before you start gives.

## 20-04

**Do:** Follow S-10 from its first step to its last; note each step whose words do not match what happens (a folder, pipeline or field named differently, a step out of order).

**Should happen:** Every pipeline and field is where S-10 says; restart and admin-reset-password ask for the installation's name; each mismatch is noted with the step's number.

## 20-05

**Do:** On the website's Tutorials, open the System administrator path; after .\eax site pdfs --tutorials, open its printed workbook.

**Should happen:** S-09 and S-10 are listed after S-08, each saying it does not work in the Lab and why; the workbook has both.

## 20-06

**Do:** Clean up: on the Backups page delete the backups S-09 and S-10 made (before-change, month-end); .\eax schedule remove <the id of 'Nightly backup'> unless it was there before; give the administrator whose password was reset a password of their own; .\eax jenkins down if Jenkins was not running before.

**Should happen:** The schedules and Jenkins are as noted at the start; no backup made by the lessons is left.
