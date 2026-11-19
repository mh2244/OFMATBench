# Moving the existing files

Unzip this folder over your repo, then run these commands from the repo root.
`git mv` keeps file history.

```bash
mkdir -p references data/templates
git mv data/00a-policy_documents/* references/
git mv data/00b-patient_forms/* data/templates/
git add .
git commit -m "Reorganize repo structure and add suite specs"
```

Then:
1. Make the repo private (Settings > General > Danger Zone > Change visibility).
2. Rename the paper title in `paper/paper.qmd` to match the benchmark name.
3. Delete this file.
