# paulosanches.io on Hostinger

The deployment configuration lives on `codex/hostinger-vps`. The VPS serves
the public `main` branch of `PauloSanches/hello` from its own copy of the
static files. This works independently of pull requests and GitHub Pages.
The containers need no GitHub token, Hostinger API key, SSH key or OpenAI API key.

## First deployment

1. Check that the VPS has Docker Compose and that ports 80 and 443 are
   available. Caddy is the only service that publishes these ports. Deploy
   the separate `farra-natal` project first to create its internal Docker
   network `natal-ingress`. Only Caddy joins it from this project. Keep the
   VPS and existing volumes when updating either project.
2. Point both apex records (`A` and `AAAA`, name `@`) at the VPS IPv4 and
   IPv6 addresses. The `www` and `natal` CNAME records target the apex.
   Leave mail and other DNS entries untouched.
3. In **VPS → Docker Manager → Compose → Compose from URL**, name the
   project `paulo-hello` and paste the raw URL of this branch's
   [Compose file](./compose.yaml). Use a tested commit SHA for repeatable
   imports. The content tracks `main` independently of the Compose version.
4. Deploy once. Look for a healthy `site` and running `sync` and `edge`
   containers. Caddy issues and renews the HTTPS certificates. Keep its
   `certificates` volume across deployments. Test <https://paulosanches.io/>
   and <https://paulosanches.io/pt/>. HTTP should redirect to HTTPS and
   `www` should redirect to the apex, preserving the path and query.

## Farra de Natal

Caddy serves <https://natal.paulosanches.io/> through the network alias
`farra-natal-v4:8080`. The game runs separately from the portfolio. Its
release and SQLite data live in persistent volumes in `farra-natal`. Keep
both volumes during redeployment. The game has its own update process.
Verify the route with `curl -fsS https://natal.paulosanches.io/healthz`.
The v4 response is `farra-v4`.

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
to `main` and compares the responses to a separate checkout. The final
verification checks both redirects, the public TLS certificates and all
published files against that same checkout. If a `main` update is rolling
out during the check, rerun it after the next sync. The existing content
and Pages workflows on `main` are unchanged.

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
