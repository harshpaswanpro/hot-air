# Data

| File | What it holds |
| --- | --- |
| `answers.csv.gz` | 30,903 rows, one per person. Four yes/no crowd marks, and how many tools they used, want and want again in six groups |
| `tools.csv` | Counts for each tool, without the people who ticked nearly everything |
| `sample_poll.csv` | A made-up poll that shows the format for `hotair poll` |

**Source:** Stack Overflow Developer Survey 2026, https://survey.stackoverflow.co/2026

**Licence:** Open Database License (ODbL) 1.0, https://opendatacommons.org/licenses/odbl/1-0/. Contents under the Database Contents License 1.0. `answers.csv.gz`, `tools.csv` and the tables made from them stay under the ODbL.

**Rebuild:** download `survey_results_public.csv` (122 MB) from the survey's page and run `hotair prepare survey_results_public.csv`. The file I used has this SHA-256:

`ad520b4d5d71f240141e63f0d6f81a3b1898cbdc69efe9ea985496533b15fc2c`
