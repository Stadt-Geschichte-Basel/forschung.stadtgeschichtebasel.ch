# Security Policy

## Project status

The Stadt.Geschichte.Basel research data platform ends on 31 December 2026. After that date, nobody maintains this repository. The project publishes no security updates after that date.

## Supported versions

| Period                 | Supported                     |
| ---------------------- | ----------------------------- |
| Until 31 December 2026 | The latest release and `main` |
| After 31 December 2026 | None                          |

## Scope

- The site is static. It runs on GitHub Pages. It has no server code, no database and no user accounts.
- The repository holds no credentials. The data export reads the public DaSCH DSP-API anonymously.
- Images and files load from DaSCH servers. Report problems in DaSCH services to [DaSCH](https://www.dasch.swiss/).
- GitHub Dependabot may report problems in dependencies. Nobody handles these reports after 31 December 2026.

## Reporting a vulnerability

GitHub private vulnerability reporting is not enabled for this repository.

- For a general problem, open a [GitHub issue](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/issues).
- For a sensitive problem, send an email to <info@stadtgeschichtebasel.ch>. Do not post details in public.

The project expects to keep this address until the end of 2031. The project gives no promise of a reply or a fix after 31 December 2026.

After the end date, fork the repository to fix a problem. The [MIT License](LICENSE) allows this.
