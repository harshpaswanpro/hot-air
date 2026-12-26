# Hot Air

**Which AI skill should a learning company teach next, and which one is just hype?**

**Short answer:** teach people to build AI agents. 897 people in a 2026 survey want to try them for the first time, and 34% of past users want to carry on. AI memory sounds as exciting, but only 18% carry on.

**[Play it](https://harshpaswanpro.github.io/hot-air/)** · [2-page memo](memo.md) · [Every number](https://harshpaswanpro.github.io/hot-air/evidence.html)

![Six balloons rise with interest, then sink to the people who would stay](assets/tour.webp)

Pick a balloon and launch it. It rises by how many people want to try the skill, then sinks to how many would likely stay.

## Results

![AI agents would keep the most first-timers](assets/findings.png)

| Skill | First-timers who want it | Past users who want to carry on | Likely stayers | Comes first |
| --- | --- | --- | --- | --- |
| AI agents | 897 | 34% (32% to 35%) | **301** (277 to 326) | 93% |
| Workflow automation | 776 | 36% (34% to 38%) | **278** (254 to 301) | 7% |
| Coding assistants | 463 | 50% (50% to 51%) | **234** (212 to 254) | 0% |
| Testing AI | 524 | 30% (28% to 32%) | **157** (140 to 176) | 0% |
| AI memory | 466 | 18% (14% to 22%) | **83** (66 to 102) | 0% |
| No-code builders | 313 | 17% (15% to 19%) | **54** (46 to 62) | 0% |

Brackets are 95% ranges. "Comes first" is the share of 2,000 repeat samples that a skill won.

- **Students flip the answer.** Workflow automation comes first for them in 98% of repeat samples.
- **493 people ticked nearly everything** and are left out. Agents win with or without them.
- **Close call:** automation would win if fewer than 31% of agent users wanted to carry on.

## How it works

1. Read the Stack Overflow Developer Survey 2026: 30,903 answers, six groups of AI tools.
2. Leave out people who ticked 80% or more of the tools in any group.
3. For each skill, count people who have never used it but want to in six months.
4. Multiply by the share of past users who want to carry on.
5. Repeat on 2,000 random samples to see how often each skill wins.

## Run it

```
pip install -e ".[dev]"
hotair rank                       # everyone
hotair rank --who students        # or india, course, sometimes
hotair poll data/sample_poll.csv  # your own community poll
hotair report                     # rebuild results, chart and pages
pytest
```

**Use it on your own community.** Make a CSV with `person, skill, used, want_next` and yes or no answers, then run `hotair poll`. The sample poll is made up, to show the format.

To run it in Docker: `docker build -t hot-air .` then `docker run hot-air rank`. I have not tested the Docker image on my own computer.

## What is inside

| Path | What it is |
| --- | --- |
| `src/hotair/` | Loading and checks, ranking, poll tool, pages |
| `data/` | One short row per person, with no names, ids or free text |
| `outputs/` | Results as CSV and JSON |
| `docs/` | The game and the evidence page |
| `memo.md` | The recommendation, the risks and the next test |
| `config.yml` | Every setting |
| `tests/` | Tests, run on every push |

## Limits

These are mostly developers who answered one survey. Wanting a skill is not paying for a course, so use the score to rank skills and not to forecast sign-ups.

## Credits

Data: [Stack Overflow Developer Survey 2026](https://survey.stackoverflow.co/2026), under the Open Database License. Not linked to Stack Overflow. Code: MIT. The 3D scene is written by hand in WebGL2, with no libraries. Built by Harsh Paswan with AI assistance.
