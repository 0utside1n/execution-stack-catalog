# Principles (template 0.2.5, DRAFT)

Every guide made from this template follows these principles. If a step and a principle disagree, the principle wins, and the mismatch is written as a row in `tracking/GAPS.md`.

**P1. Choices belong to the user; building belongs to the agent.** The agent looks things up, explains them and writes files. The user picks, approves each change, and holds every sign-in, key, payment and account.

**P2. Real choices.** Every decision shows the options from the ESC catalog for that layer, each with its limits and what it rules out later. A lens may mark a direction; it never hides an option.

**P3. Patterns, not fixed code.** A guide step describes a good result and how to test for it. Files for the tools actually chosen are written by the agent in the build, each one explained first.

**P4. Reuse before build.** Start with the chosen tool's own features, then a maintained integration; new glue comes last. Before building, tell the user what the search turned up.

**P5. Trusted sources, pinned versions.** Use official or verified sources first. For artifacts that run and need reproducibility, choose and verify an exact pin, recording the digest or checksum where applicable. Catalog latest versions are dated observations; sourced minimum versions are floors, and tested releases are evidence, not pins. Host distribution selection follows the supported-LTS rule in the step format. Nothing updates itself. *When the spec chooses `container-runtime`:* run services in containers from official images, pinned by version tag with the digest recorded, or by digest in the file. A tool installed on the host is allowed only if it can be monitored.

**P6. Private by default.** Nothing is reachable from the internet. Services listen on the local machine or a private network. Opening anything to the public is its own later step, done on purpose.

**P7. Least privilege.** A service can reach only the services it needs. Every app has a separate database login. Every agent's key is as narrow as the job allows. No token able to read the secret store is ever given to the coding agent.

**P8. Proven recovery.** Data is protected only once getting it back has been shown to work. So each step that brings in new data extends the backup to cover it and ends with a restore test, and no risky change goes ahead without a tried way to undo it.

**P9. Rehearse first.** *When the spec has two environments:* prove each step in the rehearsal environment, then rebuild the live one from the build repo, with fresh secrets and restored data. *With one environment:* rehearse risky changes on a copy or a scratch area before touching the live service.

**P10. Say what is known.** Commands carry a **Confirmed [source]** or **Check** label. "It works" needs evidence behind it. Parts of a guide that nobody has run are labelled as such.

**P11. Light and up to date.** A guide is plain text that links out for detail; it carries no programs, data sets or anything personal. Anything that can change, such as a price, a limit or a version, is looked up again at the step that relies on it.

**P12. One source of truth per thing.** The ESC catalog holds product facts. The build repo is the truth for this user's stack. Other views (a dashboard, a printout) are generated from these and never edited by hand.

**P13. Three places, three jobs.** The *guide* (`guide/` in the build repo) is read-only for the agent. The *build* (the rest of the build repo) holds no secrets. The *private store*, kept outside the repo, is where secret values and live data sit; it is closed to the agent. Restores go only to a scratch area.

Basis: the source-pattern review rated the guide's thirteen principles **keep** (stack-neutral; restore-tested backups and least privilege match the Docker and OWASP sources in its section 10). Rewritten here in ESC's words. P5 and P9 are made conditional on the stack spec (design v0.1 section 3.6). P5 adds pinning by digest in the file as an option, because the review found tag-plus-recorded-digest weaker than a digest pin (review section 3, Docker build best practices). P13 moves the guide into the build repo (design v0.1 section 4.1).
