# paulosanches.io on Hostinger

The public site follows `PauloSanches/hello` on `main`. GitHub Pages remains
available at its original URL. The VPS uses its own copy of the static files.
It needs no GitHub token, Hostinger API key, SSH key or OpenAI API key.

## First deployment

1. In Hostinger, check the existing Docker and Traefik installation. It must
   have a running Traefik instance on the external network `traefik-proxy`,
   entry points `web` and `websecure`, and the `letsencrypt` resolver. Avoid
   reinstalling the VPS or starting a second proxy.
2. In the authoritative DNS zone for `paulosanches.io`, point the apex
   (`A`, name `@`) to the VPS IPv4 address. Check any existing apex AAAA
   record also reaches this server. Keep mail, verification and unrelated
   records intact. This configuration serves the apex only.
3. In **VPS → Docker Manager → Compose → Compose from URL**, name the
   project `paulo-hello` and import the URL below after merge. For a pinned
   configuration, replace `main` in the URL with a tested commit SHA.

   `https://github.com/PauloSanches/hello/blob/main/deploy/compose.yaml`

4. Deploy once. Look for a healthy `site` and a running `sync` container.
   Wait for DNS and the certificate, then open <https://paulosanches.io/>.
   Check the Portuguese site at <https://paulosanches.io/pt/> too.

## Updates with Codex

Ask Codex to edit a branch and run these checks before opening the PR.

```sh
python3 scripts/build-locales.py
python3 -m unittest discover -s tests -v
python3 scripts/agent_content.py --check
```

Include the generated translations and Agent exports in the PR. Review the
**Check VPS portfolio** run before merging. It starts the containers on a
GitHub runner and checks the public files and excluded paths. The separate
HTTPS notice describes the current public endpoint. A green build alone
does not confirm a live deployment.

The VPS fetches `main` approximately once a minute. It switches the worktree
atomically after a successful sync, including direct pushes to `main`. CI
does not gate this switch. Only merge changes you intend to publish.
NGINX reads this volume read-only and rewrites this project's GitHub Pages
base URL in HTML, Markdown, plain text and XML. It does not execute repository
scripts. Changes to Compose or its embedded server configuration require
updating the Docker Manager project and redeploying it.

## Verification and rollback

From a clean checkout of the live revision run `python3 deploy/check.py`.
For a failed content release, revert the change through a PR. To hold a
known good revision, set `SITE_REF` in the Docker Manager project to the
full commit SHA and redeploy. Remove the override and redeploy to follow
`main` again. To revert infrastructure changes, import the last tested
Compose file into the same project.
