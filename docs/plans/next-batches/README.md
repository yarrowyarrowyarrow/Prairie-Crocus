# The next batches, ready to hand out

F369. One brief a release, each for one agent: which plants, in what order, what
each of their parts looks like in which photograph (by its iNaturalist id), what
must not change, and what to hand back. They are kept here because a session's
scratch folder does not outlive its machine, and each took an hour of looking.

- `SCRATCH` is the session's own scratch folder. The photographs are other
  people's work and are not here: fetch them again with
  `tools/hand_models/refs.py`, and each plant's facts with
  `tools/hand_models/brief.py`, for the plants a brief names.
- **Read the owner's reviews again first** (`.claude/skills/hand-models/SKILL.md`,
  step 0): a plant they have reviewed since goes to the head of its batch, with
  their words.
- Since V4.84 every plant the app counts likely to be planted in an Edmonton
  yard has a model, and V4.85 made seven of the seldom planted. What is left, 62,
  is in `.claude/skills/hand-models/queue.md`; none of it has a brief yet.
- A brief whose release has shipped is deleted by that release: its plan in
  `docs/plans/` is what is worth keeping.
