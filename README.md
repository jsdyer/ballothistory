# Ballot History

Look up federal and British Columbia election results by district, elected candidate, votes, margin and turnout where reported. [Open Ballot History](https://coolcode.ca/ballothistory/) · [Saved results](https://coolcode.ca/ballothistory/results/)

<!-- coolcode:guide -->
Each result uses district boundaries for its election. Federal elections in 2015, 2019 and 2021 use the 2013 Representation Order. The 2025 vote uses the 2023 order. A matching riding name does not guarantee the same electorate. Margins are votes separating the two leading candidates.
<!-- /coolcode:guide -->

## Data and interpretation

Official riding and candidate results from Elections Canada and Elections BC. Each result identifies the edition. Published landing pages contain actual rows and summaries in HTML. The browser downloads the selected group and filters it locally. No search terms are sent to providers. Choosing an official source link opens the provider website.

- [Elections Canada official voting results](https://www.elections.ca/content.aspx?section=res&dir=rep/off/45gedata&document=summary&lang=e)
- [Elections BC provincial results and attribution](https://elections.bc.ca/resources/results/provincial-election-results/)

## Expand or customize

Edit `web/config.json` to set the default group, add a saved search to `pages`, or update a source under `inputs`. Search accepts terms beyond the examples. A saved search must match a real record before publication. The source adapter in `scripts/refresh.py` defines units and reporting periods. The optional `COOLCODE_SOURCE_CACHE` directory can contain previously downloaded original inputs under the filenames used by the adapter.

## Refresh and publish

Use Python 3.12 and Node 22 or later. The refresh uses a pinned PDF reader for Elections BC’s 2024 Statement of Votes. Run from the repository root.

```sh
python3 -m pip install --require-hashes -r scripts/refresh-requirements.txt
python3 scripts/refresh.py
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 scripts/build.py
python3 -m http.server 8000 --directory dist
```

Install `tests/browser-requirements.txt` and Playwright Chromium to run `python3 tests/browser_smoke.py`. Set `CHROMIUM_PATH` to use an installed Chromium. Enable GitHub Pages with **GitHub Actions** as the publishing source. The Pages workflow builds the checked-in capture on pushes to main. Scheduled and manual runs fetch the sources, validate the records, test the site, save the good capture and publish it. The refresh schedule is `19 10 5 * *` UTC. A failed fetch or validation stops publication. No API key is required.
