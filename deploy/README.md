# paulosanches.io on Hostinger

The deployment configuration lives on `codex/hostinger-vps`. The VPS serves
the public `main` branch of `PauloSanches/hello` from its own copy of the
static files. This works independently of pull requests and GitHub Pages.
The containers need no GitHub token, Hostinger API key, SSH key or OpenAI API key.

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
   project `paulo-hello` and import the tested configuration below. The URL
   pins only the Docker Compose settings. The content still tracks `main`.

   `https://raw.githubusercontent.com/PauloSanches/hello/b2183f7a9030640a4795413a6374d5dc91b9e1a7/deploy/compose.yaml`

4. Deploy once. Look for a healthy `site` and a running `sync` container.
   Wait for DNS and the certificate, then open <https://paulosanches.io/>.
   Check the Portuguese site at <https://paulosanches.io/pt/> too.

## Updates with Codex

Ask Codex to update the portfolio from the latest `main` and run these
checks in the content checkout before publishing.

```sh
python3 scripts/build-locales.py
python3 -m unittest discover -s tests -v
python3 scripts/agent_content.py --check
```

Include the generated translations and Agent exports in the revision
published to `main` using the existing repository permissions. Content
changes on the deployment branch alone will not appear on the site.

The **Check VPS portfolio** workflow runs on pushes to the deployment
branch. It verifies the containers at a pinned revision, then switches
to `main` and compares the response to a separate checkout. The separate
HTTPS notice describes the current public endpoint. A green build alone
does not confirm a live deployment. The existing content and Pages
workflows on `main` are unchanged.

The VPS fetches `main` approximately once a minute. It switches the worktree
atomically after a successful sync, including direct pushes to `main`. CI
does not gate this switch. Only publish reviewed changes to `main`.
NGINX reads this volume read-only and rewrites this project's GitHub Pages
base URL in HTML, Markdown, plain text and XML. It does not execute repository
scripts. Changes to Compose or its embedded server configuration require
updating the Docker Manager project and redeploying it.

## Verification and rollback

From a checkout of this deployment branch run
`python3 deploy/check.py https://paulosanches.io /path/to/clean-main-checkout`.
For a failed content release, revert the content change on `main`. To hold a
known good revision, set `SITE_REF` in the Docker Manager project to the
full commit SHA and redeploy. Remove the override and redeploy to follow
`main` again. To revert infrastructure changes, import the last tested
Compose file into the same project.
