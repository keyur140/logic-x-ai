# FAQ: common questions

*Short answers in easy language. New words are explained in the [Glossary](Glossary).*

## The study

**Are there results yet?**
No. The [final run](Confirmatory-run) is still collecting answers. All scores are made at once, in one run, after the last answer is in. That is expected around the end of February 2027. [Live progress](Live-progress) shows how many answers are saved, never a score.

**What is the question?**
When someone works with an AI helper, does good logical thinking decide who gains the most? And if so, is that because good reasoners catch the AI's mistakes?

**Do people take part?**
No. 28 AI models of very different sizes are the "solvers". No people, no personal data.

**Then what can it say about people?**
Not directly. It is a controlled test of one rule: does the better reasoner gain more when the helper can be wrong? With AI models, everything can be controlled and repeated exactly. If the rule holds here, a study with people is the natural next step.

**What is a "planted mistake"?**
On half of the hard puzzles, the helper is told to make one small logic slip, in a solution that looks as good as a correct one. So the study knows exactly where the mistakes are, and can count who notices them. [See an example](Study-design#an-example).

**Is the helper wrong all the time?**
No, only on half of the hard puzzles, picked at random (144 of 300). If it were always wrong, a solver that simply distrusts everything would look clever.

**How do you know the right answers are right?**
Code works them out by checking every possible case, or by plain arithmetic. A second, independent method checks them again in every run. No person and no AI judges an answer.

**Could a model have seen the puzzles before?**
Not the main ones. Code makes them from a published recipe and a fixed number (the seed), and the real set was sent to no model before the plan was registered. The four public question sets may have been seen by some models. They only serve as side checks and to measure general knowledge.

**What if the idea is wrong?**
Then the report says so, just as clearly. The plan fixes in advance what counts as "supported", so nobody can move the goal later.

## Trust

**What does "frozen" mean?**
Before the real run, every study file got a fingerprint (SHA-256). If one letter changes, the fingerprint changes, and the code refuses to start the real run. You can [check this yourself](Check-it-yourself), even in your browser.

**Has anything changed since the plan was registered?**
Yes, and all of it is public. The licence changed (version 0.3.0), the models run on other free machines than planned (R1), and one mistake in the statistics code is corrected so that it follows the plan (R2, next question). No question, prompt, model setting or registered test changed. See [`DEVIATIONS.md`](https://github.com/keyur140/logic-x-ai/blob/main/DEVIATIONS.md) and [the changes during the run](https://github.com/keyur140/logic-x-ai/blob/main/fullrun/DEVIATIONS_RUN.md).

**Has anything gone wrong?**
Yes. The most important one: the *second* helper (Gemma 4 31B) failed the registered checks on most hard puzzles, so repeating the main test with it will be weak. The main helper passed. Also, 11 of about 211,000 answers are missing so far, because two tiny models repeated themselves without end. And a rehearsal of the final run with made-up answers (31 December 2026) found a mistake in the frozen statistics code: it would have taken Gemma as the main helper instead of gpt-oss-120b. That is corrected for the final run, and it was found before any real score was looked at. Everything is written down in [Confirmatory run](Confirmatory-run) and in [the changes during the run](https://github.com/keyur140/logic-x-ai/blob/main/fullrun/DEVIATIONS_RUN.md).

**Does the author know how it is going?**
Only how many answers are saved. No score is looked at before the last answer is in. (One line in the job logs says how many of a finished model's 3 modes fail the quality checks. That is a count, not a score, and nothing was changed because of it.)

**Who made the decisions, and what did AI do?**
The idea, the questions and all 30 design decisions are the author's ([the list](https://github.com/keyur140/logic-x-ai/blob/main/DECISIONS.md)). An AI assistant (Claude, by Anthropic) helped to write code and texts under the author's direction. The author takes full responsibility. More: [How to cite and AI use](How-to-cite-and-AI-use).

## The run

**Why does it take so long?**
Because it is free. Some models run on free online services that allow only 100 questions a day per model and account. The author chose to wait instead of paying or swapping models.

**What does it cost?**
USD 0.

**Can I run it myself?**
Yes. The checks take minutes, a small practice run with made-up models takes about one minute, and the whole study takes weeks. Start with [How to run it](How-to-run-it).

## Use it

**May I use the code, puzzles or data?**
Yes. The code is AGPL-3.0: free to use and change, but if you offer it to others, also as an online service, you share your source code too. For closed products there is a paid licence. Puzzles, documents and data are CC BY 4.0: free to use if you name the author.

**How do I cite it?**
See [How to cite](How-to-cite-and-AI-use).

**I found a mistake. What now?**
Thank you! [Tell us here](https://github.com/keyur140/logic-x-ai/issues/new/choose). For a security problem, please write privately ([how](https://github.com/keyur140/logic-x-ai/blob/main/SECURITY.md)).

**What is KP26 Research Lab?**
The author's personal research name. It is not a registered company, and this is not an official Brunel University London project.
