# 10 Website and search

The website, its search engine settings and the app's links. No test data.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 10-01

**Do:** python tools\build_website.py; commit; push.

**Should happen:** services\web\public\site\<version> written; sitemap.xml beside index.html; the older copies point to the newest.

## 10-02

**Do:** Open https://gauravvermaea.github.io/EA-Explorer/ and a How do I page; view the page source.

**Should happen:** A description, a canonical address and og: tags on every page.

## 10-03

**Do:** https://gauravvermaea.github.io/EA-Explorer/googlef48bec6a2e459c79.html and the same on EA-Explorer-Deploy.

**Should happen:** Each shows the verification line; Search Console verifies both.

## 10-04

**Do:** Search Console: submit sitemap.xml for both; URL inspection › Request indexing for both home pages.

**Should happen:** Sitemaps read; pages 'Discovered' then 'Indexed' within days to weeks.

## 10-05

**Do:** GitHub: each repository's About: description, website and topics set.

**Should happen:** Shown on the repository's page.

## 10-06

**Do:** In the app: Documentation › On GitHub (and the ? menu).

**Should happen:** The code repository, the deploy repository, the website and the deploy page open in new tabs.

## 10-07

**Do:** The website's home and install pages.

**Should happen:** The box pointing to the deploy page; the reports and viewpoints counts say 154 and 58.

## 10-08

**Do:** Clean up: nothing to remove. The website, the sitemaps and both googlef48bec6a2e459c79.html files stay (Search Console checks the file again).

**Should happen:** Nothing was made that should go.
