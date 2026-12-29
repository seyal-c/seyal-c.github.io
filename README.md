# SEYAL Website

SEYAL is a social-value delivery and evidence platform for UK places, connecting companies, NGOs and community organisations, and volunteers.

The trust rule is simple: project money moves directly from company to NGO. SEYAL never holds, pools, splits or moves project funds. SEYAL records each stage separately - Committed, Transferred, Received, Spent and Balance - so a commitment is never presented as money received.

## What this repository is

This repository contains the public SEYAL marketing website as one self-contained `index.html` file. Images are embedded in the page, so the site has no build step and no runtime dependencies beyond Google Fonts.

Open `index.html` in a browser, or serve the folder with any static file server:

```bash
python3 -m http.server 8000
```

Then visit `http://localhost:8000`.

## Honest status

- The Liverpool pilot is proposed, not secured. No partners, customers or funding are claimed.
- Pricing shown on the site - Starter GBP 99 per month, Professional GBP 249 per month, Enterprise from GBP 499 per month, with NGO, community organisation and volunteer access free - is a pricing hypothesis, not a launched price list.
- Sample project figures on the site are fictional and labelled as sample data, shown to demonstrate the record.
- The enquiry builder on the site sends nothing. It builds an enquiry summary in the browser only.

## Tests

Standard library only, no installation needed:

```bash
python3 -m unittest discover -s tests -v
```

The tests check the page structure, the trust-rule and honest-status wording, internal anchors, embedded images, and that no secret-like strings or forbidden dash characters are present.
