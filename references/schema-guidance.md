# Structured data guidance

Allowed only when the page actually shows the content.

| Page | Schema |
|---|---|
| Home | Person, WebSite |
| About | ProfilePage with Person mainEntity |
| Project page | SoftwareApplication / WebApplication when truly software; otherwise CreativeWork |
| Article (only when it exists) | Article or TechArticle |
| Book (only if publication status is real) | Book |
| Dataset (only if a real dataset is public) | Dataset |
| Navigation | BreadcrumbList |

SoftwareApplication safe fields: name, alternateName, description, url, author, codeRepository, sameAs, keywords, applicationCategory, softwareVersion, license, programmingLanguage.

Never add: aggregateRating, review, offers.price, downloadCount, userCount, endorsements, or fields not visible on the page.

hreflang: only when real language-specific pages exist (`en`, `zh-CN`, `x-default`). Never declare hreflang for machine-translated empty pages.
