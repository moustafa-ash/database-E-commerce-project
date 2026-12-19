# Phase 6 continuation — final native build and private submission

Execute **Phase 6 only**. Work within `D:\Database lab\Project-2304252-2304248-2304250-2304240`, submission folder `project-2304252-2304248-2304250-2304240`. Read AGENTS.md, the original DB Project Fall2026.pdf, MASTER_PLAN.md, PROJECT_STATUS.md, DECISIONS.md, REQUIREMENTS_MATRIX.md, handoffs/phase-5.md and PHASE6_VERIFICATION.md.

The English academic report, editable HTML/CSS, README, embedded earlier bilingual screenshots and 46 new native bilingual captures are prepared. The physical schema and application code are the previously verified Phase 5 implementation. Names, roles and contributions for the four known student IDs remain editable placeholders as agreed. Do not invent them. The current Phase 6 status and actual command results are in PHASE6_VERIFICATION.md.

## Remaining acceptance work

1. Inspect Git and the native MySQL84 service/version, saved `finjan-setup` identity, scoped grants, runtime accounts, actual schema objects and original global trigger setting. The user started the stopped service in Phase 6. The last verified original setting is 0. The setup account has no global setting privilege. Have the authorized DBA (existing native DBeaver administrator connection) temporarily execute `SET GLOBAL log_bin_trust_function_creators=1;` after recording the original value. Check it through the saved setup path.
2. In an isolated fresh checkout within the project directory, follow the README. A previous isolated checkout is available under ignored `.phase6-fresh/`; it installed the pinned Python and Node dependencies and generated its ignored private grants using the authorized local runtime configuration. Use current committed source in the fresh checkout. Record checksums of every development table before rebuilding. Verify credentials and schema ownership. With the temporary DBA setting active, run:

   ```powershell
   & .\website\scripts\rebuild-db.ps1 -Database finjan_test -Reset -Smoke
   & .\website\scripts\rebuild-db.ps1 -Database finjan_test -Reset -Seed
   ```

   Never drop or reset `finjan` for verification. Reapply the generated private `website/instance/runtime-grants.sql` with the authorized DBA, because dropping procedures removes direct grants. Restore the original global value 0 after the builds, including on errors. Check both runtime identities, seven public procedure grants and independent development table checksums.
3. With packages installed in the isolated checkout, set NODE_PATH to the checkout's `website/instance/node_modules` and run `website/.venv/Scripts/python.exe website/scripts/verify.py`. Record actual exit codes and SQL/application/browser counts, coverage and final schema/data/grant settings. This must follow the actual fresh DDL build. Preserve the known development data and fresh test seed.
4. Update the Phase 6 report's verification status and measured results, print PDF again with the README command, inspect every rendered page, validate from the fresh checkout and update status, decisions, traceability and actual verification documentation. Check staged package and history for private values and excluded paths; commit logically.
5. The requested new repository [moustafa-ash/project-2304252-2304248-2304250-2304240](https://github.com/moustafa-ash/project-2304252-2304248-2304250-2304240) already exists and was independently verified as private and empty. Local origin is configured. Publish the final verified commit only after fresh acceptance, then independently confirm private visibility, required submission folder and uploaded commit/paths. Do not publish the private .env, runtime grants, local uploads, or unrelated files and databases.

Provide the final result, private repository link, commit hash, report and README links, actual tests, placeholders and any isolated verification caveats. Stop after Phase 6.
