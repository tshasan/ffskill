# Code area mode

The goal is a contributor who can change and review this code alone.

## Map the area

Read the area's in-tree docs, entry points, one real caller, and one test.
Split it into four to ten topics a contributor must handle, each anchored to
a file or symbol. For the session store, these might be collecting tab state,
the parent and content split, writing state to disk, restoring a window, and
the tests that cover restore.

Done when every topic names the code where the learner will see it.

## Placement

Tell the learner you will start with a few questions. Ask three to five, one
at a time, from easy to hard and spread across the topics. Hold back teaching
until placement is done. Then show the progress table and suggest a first
topic. The learner can pick another.

## Levels

Score each topic on the stages of working in Firefox code:

| Level | The learner can |
| --- | --- |
| 0 | nothing yet |
| 1 | find it: locate the code, its tests, and its owner |
| 2 | trace it: follow a real flow through the code and say what each step does |
| 3 | change it with help: make a small patch with hints |
| 4 | change it alone: write a correct patch and a test that would catch a regression |
| 5 | review it: find what is wrong in someone else's patch and explain the rule it breaks |

Show the table whenever a level changes or the learner asks for progress:

| Topic | Level | Focus |
| --- | --- | --- |
| collecting tab state | 2 | ← now |
| writing state to disk | 1 | |

## Moving up

- Raise a topic only after two separate successes. At least one has to come
  from recall, not right after an explanation.
- When the learner misses a surprise review question on a topic, lower its
  level and work it again.
- Level 4 needs a real patch, written by the learner, with a test that fails
  without it. Run the test both ways.
- Level 5 needs a patch review that finds a real problem, such as a race on
  tab close or state lost across a process switch, plus an explanation a new
  contributor could follow.

## Finish

Finish when every topic reaches level 4, or level 5 if the learner asked for
it. Then give a final round: one question per topic and one task that spans
them, such as tracing a user action from the UI to the code that handles it,
or reviewing a small patch to the area. On a pass, show the table, the
weakest topic, and what to read next. On a miss, go back to the topics that
failed.
