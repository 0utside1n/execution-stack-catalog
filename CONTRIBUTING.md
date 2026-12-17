# Contributing

Thanks for helping. Small, sourced corrections are the most useful.

## Report a wrong or old fact

Open an issue with the entry name, what is wrong, and a link to an official source.

## Change or add an entry

1. Read [formats/README.md](formats/README.md). Entries hold facts only: no scores, no "best".
2. Edit or add one file in `catalog/entries/`. Link an official source for every fact that can change, such as price, license or version, and set the date you checked it. Tag every layer the thing really does, with a source for each ([rule 4](formats/README.md#rules-for-entries)).
3. Leave out anything personal: names, emails, account details, local paths and your own stack files.
4. Run the checks from the repository root:

```bash
python3 -m pip install -r checks/requirements.txt
python3 checks/esc_check.py
python3 checks/test_guide_checks.py
python3 checks/test_asset_checks.py
python3 checks/test_scrub_check.py
```

5. Open a pull request that says what changed and why. Keep it to one topic.

## If you used AI

That is fine. Check the result yourself, and name the assistant on the last line of the commit message, for example `Assisted-by: Claude`. No email addresses.

## License of contributions

By contributing you agree that your code is MIT and your catalog or documentation text is CC BY 4.0, as in [LICENSE](LICENSE.md).
