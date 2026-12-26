# Ballot History

Find federal, British Columbia and Ontario election results by riding, including candidate votes, winning margins and turnout where reported. [Open Ballot History](https://coolcode.ca/ballothistory/) · [Saved results](https://coolcode.ca/ballothistory/results/)

<!-- coolcode:guide -->
In 2025 the federal winners in Kelowna and Yorkton—Melville each received 28,702 votes. Pick the closer finish, reveal the runners-up and find a third winner with that exact count in 2021. Try Lead for two races decided by 153 votes. Each result uses the boundaries of its election.
Open Same boundaries and search Langley. Compare estimated 2021 party shares with the 2025 count inside each new district. Filter to places where different parties came first.
From a **Federal 2025** result, follow the same district into Civic Lookup for census figures or Vote Record for House decisions. If more than one MP appears, choose the person you want to follow.
<!-- /coolcode:guide -->

## Where else did the same number turn up?

[Start with the two winners](https://coolcode.ca/ballothistory/#match=winner.28702.match). Choose a riding to guess where the finish was closer. **Top two** shows the counts on a shared vote scale. **All valid votes** changes the scale to 0–100% of the valid votes in each riding. Add [the third result from 2021](https://coolcode.ca/ballothistory/#match=winner.28702.full.more) or select **Surprise me** for another exact match in the selected category. Your choice of riding in the guessing step stays in the browser and disappears on reload.

| General election and district | First | Second | Lead | Valid votes |
| --- | ---: | ---: | ---: | ---: |
| [2025 · Kelowna · 59016](https://coolcode.ca/ballothistory/?group=Federal+2025&q=fed-2025-59016#rows) | 28,702 | 27,620 | 1,082 | 58,841 |
| [2025 · Yorkton—Melville · 47014](https://coolcode.ca/ballothistory/?group=Federal+2025&q=fed-2025-47014#rows) | 28,702 | 5,338 | 23,364 | 37,013 |
| [2021 · Scarborough—Rouge Park · 35097](https://coolcode.ca/ballothistory/?group=Federal+2021&q=fed-2021-35097#rows) | 28,702 | 9,628 | 19,074 | 45,720 |

Check the district number in Elections Canada’s [2025 Table 11](https://www.elections.ca/res/rep/off/ovrGE45/62/data_donnees/table_tableau11.csv) and [Table 12](https://www.elections.ca/res/rep/off/ovrGE45/62/data_donnees/table_tableau12.csv) or [2021 Table 11](https://www.elections.ca/res/rep/off/ovr2021app/53/data_donnees/table_tableau11.csv) and [Table 12](https://www.elections.ca/res/rep/off/ovr2021app/53/data_donnees/table_tableau12.csv). Use valid votes in Table 11 and rank the counts in Table 12. The lead subtracts second place from first. Kelowna’s gap was 1,082 ÷ 58,841 × 100, or 1.84 percentage points. Rejected ballots are excluded.

In 2019, [Port Moody—Coquitlam and Yukon](https://coolcode.ca/ballothistory/#match=lead.153.full) shared the smallest lead in the federal election. The same 153 votes represented gaps of 0.28 and 0.73 percentage points. In [two more ridings](https://coolcode.ca/ballothistory/#match=valid.50635.full), 50,635 valid votes produced very different winning shares. Expand **Check these counts** to see the district codes and official files for each selection.

The build groups exact integers separately for winning votes, lead and total valid votes in the four federal general elections covered here. It excludes the annulled Terrebonne result from 2025. Each number needs at least two district results in its category. The comparisons describe separate contests and cannot identify individual voters. The general search, provincial returns and redistributed estimates remain separate.

## Data and interpretation

Federal elections in 2015, 2019 and 2021 use the 2013 Representation Order. The 2025 vote uses the 2023 order. A matching riding name does not guarantee the same electorate.

Official riding and candidate results from Elections Canada, Elections BC and Elections Ontario. Each result identifies the edition. Published landing pages contain actual rows and summaries in HTML. The browser downloads the selected group and filters it locally. No search terms are sent to providers. Choosing an official source link opens the provider website.

- [Elections Canada official voting results](https://www.elections.ca/content.aspx?section=res&dir=rep/off/45gedata&document=summary&lang=e)
- [Elections BC provincial results and attribution](https://elections.bc.ca/resources/results/provincial-election-results/)

- [Elections Ontario official election returns](https://www.elections.on.ca/en/resource-centre/elections-results.html)

The 2025 Ontario return separates the general election from earlier by-elections. The import checks the candidate count and valid ballots against the district summary for all 124 ridings. The turnout denominator is the revised voters list.

## Expand or customize

The offline build writes `dist/data/matches.json` from the retained federal records. It reconciles matching counts against the candidate files. To change the examples, set `matches.presets` in `web/config.json` to repeated vote counts for `winner`, `lead` and `valid`. A missing example fails the build. The `exclude` list uses the complete year and district identifier. Review official changes and the coverage note before changing that list. Run the tests and build below, then check `#match=winner.28702.top` and the district and source links. Each comparison link stores the field, count, stage and optional extra year.

Edit `web/config.json` to set the default group, add a saved search to `pages`, or update a source under `inputs`. Search accepts terms beyond the examples. A saved search must match a real record before publication. The source adapter in `scripts/refresh.py` defines units and reporting periods. The optional `COOLCODE_SOURCE_CACHE` directory can contain previously downloaded original inputs under the filenames used by the adapter.

## Refresh and publish

The collector requests PDF or CSV explicitly. After an HTTP 406 it retries the same official URL once accepting any media type. The same parser and district checks still apply. Persistent failures leave the previous publication intact. To recover a blocked runner, run the complete refresh and checks below on a connection that can reach all publishers, then commit the verified capture.

Use Python 3.12 and Node 22 or later. The refresh uses a pinned PDF reader and its AES provider. The public Ontario return opens without a password but uses encrypted PDF objects, so the reader needs both packages. Run from the repository root.

```sh
python3 -m pip install --require-hashes -r scripts/refresh-requirements.txt
python3 scripts/refresh.py
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 scripts/build.py
python3 -m http.server 8000 --directory dist
```

Install `tests/browser-requirements.txt` and Playwright Chromium to run `python3 tests/browser_smoke.py`. Set `CHROMIUM_PATH` to use an installed Chromium. Enable GitHub Pages with **GitHub Actions** as the publishing source. The Pages workflow builds the checked-in capture on pushes to main. Scheduled and manual runs fetch the sources, validate the records, test the site, save the good capture and publish it. The refresh schedule is `19 10 5 * *` UTC. A failed fetch or validation stops publication. No API key is required.

## Compare elections on the same boundaries

[Try Cloverdale–Langley City](https://coolcode.ca/ballothistory/boundaries/?id=59006). Elections Canada’s [2023 Order transposition](https://www.elections.ca/content.aspx?dir=rep/tra/2023rep&document=p5&lang=e&section=res) supplies estimates for all 343 districts. We check the long-format party counts against the summary, subtract rejected ballots from total ballots by using only valid votes, then join to [official 2025 results](https://www.elections.ca/content.aspx?section=res&dir=rep/off/45gedata&document=summary&lang=e) by federal district number. Others pools parties outside the six named groups, unaffiliated candidates and independents. The regional summary also counts first-place parties for the original 338 districts, the 343 redistributed estimates and the 343 election results. The original 2021 riding details remain in the separate election results view. This comparison cannot reconstruct individual choices.

The two completed elections form a fixed edition. Run `python3 scripts/boundaries.py` to regenerate from the published tables and the stored 2025 returns. Local copies are accepted with `--votes FILE --summary FILE`. Hashes and the date of retrieval accompany the output. Main capture refreshes check the party totals and preserve the edition. No accounts or keys are needed. The riding number is shareable in the URL and filters run locally.

## Follow a federal district

Try [Halifax in 2025](https://coolcode.ca/ballothistory/?group=Federal+2025&q=fed-2025-12006#rows) or [the same map comparison](https://coolcode.ca/ballothistory/boundaries/?id=12006). The build checks all 343 district numbers, election keys, provinces and valid vote totals against the comparison data. A 2025 federal result carries its district number into Civic Lookup or Vote Record. Provincial results and other federal elections use different boundaries and cannot use these links. Unknown or duplicate comparison IDs require a new selection.

The 2021 estimate places votes on the new map. The 2025 totals are the original general election count. [Elections Canada’s notice](https://www.elections.ca/content.aspx?dir=pre&document=feb1326&lang=e&section=med) explains why Terrebonne’s result was annulled. House session 45-1 can include more than one MP for a district. Only recorded participants matching its name and province appear in Vote Record.

## Find a close race

[Order the 2025 federal results in Ontario by votes separating the top two candidates](https://coolcode.ca/ballothistory/?group=Federal+2025&facet=Ontario&order=closest). Choose **Order by** to rank the full set of matching results before paging through them. Each link preserves the order. A province stays selected when switching to another election covering it. Clear resets the search, region and order within the selected election.

Margins compare votes, so a smaller margin need not mean a smaller percentage gap. The original 2025 count for Terrebonne is flagged as annulled. Turnout sorting puts missing values last. Expand a riding to see each candidate’s votes and share of valid votes. The bars use a common 0–100% scale.
