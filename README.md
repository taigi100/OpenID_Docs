# OAuth++ Documentation

Documentation for [OAuth++](https://www.fab.com/listings/ededcd3b-001b-4cf1-b23e-1aecd42d3842), an extensible OAuth 2.0 and OpenID Connect authentication plugin for Unreal Engine.

Published site: <https://taigi100.github.io/OpenID_Docs/>

## What is documented

- Getting started from installation to a first login.
- OAuth 2.0 and OpenID Connect concepts needed to configure a provider.
- Flow selection, public/confidential clients, PKCE, redirect URIs, tokens and backend requirements.
- Enterprise SSO, Keycloak, Microsoft Entra ID, Okta and custom OpenID Connect providers.
- Built-in Google, Facebook and Twitch support.
- Calling authenticated APIs, token lifecycle and multiple sessions.
- Security, troubleshooting, Blueprint and C++ API reference.
- AI coding-agent integration files: [`llms.txt`](llms.txt), [`llms-full.txt`](llms-full.txt) and [`SKILL.md`](SKILL.md).

## Source of truth

The documentation is based on the OAuth++ 1.0.0 public headers and the current Fab listing. Provider configurations marked "untested" are compatibility guidance, not official support. Verify engine versions, platforms and provider behavior for the package you use.

## Local development

The site uses Jekyll and the Just the Docs theme.

```bash
bundle install
bundle exec jekyll serve
```

Open <http://localhost:4000/OpenID_Docs/>.

To build only:

```bash
bundle exec jekyll build
```

The generated site is written to `_site/`.

The GitHub Pages workflow uses Ruby 3.0. The Gemfile includes a few stdlib gems that Ruby 3.4 no longer bundles by default. If a local Ruby 3.4 build fails while loading `sassc`/`libsass`, use Ruby 3.0 or 3.3 for the site preview; this is a Jekyll 4.3/SassC toolchain issue, not a documentation issue.

## Regenerate consolidated agent documentation

`llms-full.txt` is generated from the Markdown pages:

```bash
python3 scripts/build-llms-full.py
```

Run it after editing documentation pages. The script strips front matter, makes internal links absolute and appends the agent skill.

## Repository layout

```text
index.md                     Documentation home
docs/                        Documentation pages
docs/providers/              Provider guides
docs/login_flows/            Flow guides
docs/api/                    Blueprint and C++ API reference
llms.txt                     Compact agent index
llms-full.txt                Consolidated Markdown documentation
SKILL.md                     Downloadable agent skill
_plugins/copy_agent_skill.rb Copies SKILL.md as a static Markdown download
scripts/build-llms-full.py   llms-full.txt generator
_config.yml                  Jekyll configuration
```

## Contact

- Email: <contact@taigi100.com>
- Discord: `taigi100`
- Fab: <https://www.fab.com/listings/ededcd3b-001b-4cf1-b23e-1aecd42d3842>

## License

Documentation content is provided under the repository's existing license. OAuth++ itself is a commercial Fab product.
