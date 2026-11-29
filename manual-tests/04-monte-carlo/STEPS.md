# 04 Monte Carlo

Ranges instead of single numbers (Release 14.7). Inputs and expected figures: 04-monte-carlo\monte-carlo-inputs.xlsx.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 04-01

**Do:** In the project 'Protea claims modernisation (test)' › Monte Carlo tab: + A new study, Roadmap, 'Claims programme 2027' (weeks).

**Should happen:** An empty roadmap study.

## 04-02

**Do:** Type the six work packages from sheet 'Roadmap (weeks)' with what each waits for; target 26 weeks; Run.

**Test data:** monte-carlo-inputs.xlsx

**Should happen:** Mean 27.0, P50 26.9, P80 29.1, P90 30.3 weeks; 20% by 25 weeks; 88% by 30. WP3 drives it most. The S-curve and histogram are in colour.

## 04-03

**Do:** Add the group 'Guidewire' (medium) with WP3 and WP5; Run.

**Should happen:** The same mean, a wider spread: P90 about 30.9.

## 04-04

**Do:** Run it again with nothing changed.

**Should happen:** Exactly the same figures (the same seed): the run's digest is the same.

## 04-05

**Do:** Type a high lower than its low on one row.

**Should happen:** Refused, naming the row.

## 04-06

**Do:** Make WP1 wait for WP6.

**Should happen:** Refused: a loop, named.

## 04-07

**Do:** Ask your AI the text of 04-monte-carlo\PROMPT.txt (it makes the four studies through MCP).

**Test data:** 04-monte-carlo\PROMPT.txt

**Should happen:** Each study shown before it is saved, saved only after your yes, then run; the figures match the 'Expected results' sheet.

## 04-08

**Do:** Business case study's result.

**Should happen:** Mean net R2.6m; 86% chance it pays for itself; Fraud losses avoided drives it most.

## 04-09

**Do:** Risk study's result, before and after controls.

**Should happen:** Before: mean R1.4m a year, 7.5% chance of more than R5m, 38% of years with no loss. After: R0.9m, 4.5%, 57%.

## 04-10

**Do:** Scenarios study's result.

**Should happen:** Weighted: B best 69%, A 21%, C 10%.

## 04-11

**Do:** The organisation's risk scale (Monte Carlo tab › The organisation's risk scale): set a currency and the 1-5 amounts; a risk given as Likelihood and Impact 1-5.

**Should happen:** It is turned into a chance and a loss from the scale.

## 04-12

**Do:** Export or print the project report.

**Should happen:** The Monte Carlo results are in it.
