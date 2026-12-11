# Pending: GitHub Action for daily auto-update

The file `update.yml` in this directory is the GitHub Action that regenerates
`data/` every day at 06:00 UTC. It is kept here, not under `.github/workflows/`,
because the PAT this repo was initially pushed with lacks the `workflow` scope
and GitHub therefore refuses to accept `.github/workflows/*` paths from that
token.

## To activate (one-time, from Dylan's Mac or any shell with a PAT that has `workflow` scope)

```bash
git clone https://github.com/hockey100050/gpumedian-price-series.git
cd gpumedian-price-series
mkdir -p .github/workflows
git mv .github-pending/update.yml .github/workflows/update.yml
git commit -m "ci: enable daily auto-update workflow"
git push
```

Alternatively, create the file directly in the GitHub web UI (which uses a
session cookie, not the PAT, and therefore accepts workflow writes).

No secrets are required to run this workflow; it uses the repo's default
`GITHUB_TOKEN` to commit.
