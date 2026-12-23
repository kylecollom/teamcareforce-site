# TEAM CareForce website

Static site for TEAM CareForce (in-home CNA care, South Carolina). Built by Amplify Marketing.

- Edit page content in `src/*.html`, then run `python3 build.py` to regenerate `site/`.
- `site/styles.css` holds all styles.
- `site/motion.js` triggers the animations; their looks and timings are in the "motion" section of `site/styles.css`. Visitors with reduced motion turned on see the still page.
- Netlify publishes the `site/` folder (no build command). Care requests use the Netlify Form `care-request`.
- Photos in `site/img/stock/` are temporary stock fillers (see PHOTO-CREDITS.md). Replace before treating this as a client launch.
