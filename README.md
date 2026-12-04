# Noventra Corporate Services – Website

Static multi-page site (HTML/CSS/JS, no build tooling needed to host).

- Pages: Home, About, Services, Industries, Why Noventra, HR Store, Free Resources, Knowledge Centre, Careers, Contact
- Images are placeholders (`.ph` blocks) – replace with real photos.
- WhatsApp: set your number in `assets/js/main.js` (`WA_NUMBER`, digits only, with country code).
- Versioning: CSS, JS, logo and favicon links carry `?v=1.1.0`. Bump `VERSION` in `build.py` and run `python3 build.py` to regenerate all pages.
