
"""WorldPulse static publisher. Standard library only; no API keys."""

import concurrent.futures as cf
import datetime as dt
import email.utils
import hashlib
import html
import json
import os
from pathlib import Path
import re
import urllib.request
from urllib.parse import urlsplit, urlunsplit
import xml.etree.ElementTree as ET


# ============================================================
# WEBSITE CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

UTC = dt.timezone.utc
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

BASE = os.getenv(
    'SITE_URL',
    'https://gvishesh80-arch.github.io/Worldpulse/'
).rstrip('/') + '/'

GA_MEASUREMENT_ID = 'G-FSDQHFRT99'


# ============================================================
# NEWS SOURCES
# ============================================================

FEEDS = [
    ('World', 'BBC',
     'https://feeds.bbci.co.uk/news/world/rss.xml'),

    ('Business', 'BBC',
     'https://feeds.bbci.co.uk/news/business/rss.xml'),

    ('Science', 'BBC',
     'https://feeds.bbci.co.uk/news/science_and_environment/rss.xml'),

    ('Technology', 'BBC',
     'https://feeds.bbci.co.uk/news/technology/rss.xml'),

    ('Asia', 'BBC',
     'https://feeds.bbci.co.uk/news/world/asia/rss.xml'),

    ('India', 'The Hindu',
     'https://www.thehindu.com/news/national/feeder/default.rss'),

    ('World', 'Al Jazeera',
     'https://www.aljazeera.com/xml/rss/all.xml')
]


# ============================================================
# GOOGLE ANALYTICS AND CONSENT MANAGEMENT
# ============================================================

GOOGLE_ANALYTICS = '''
<script>
(function () {
    "use strict";

    var measurementId = "__GA_ID__";
    var consentKey = "worldpulse_analytics_consent";
    var analyticsStarted = false;

    function getConsent() {
        try {
            return localStorage.getItem(consentKey);
        } catch (error) {
            return null;
        }
    }

    function saveConsent(value) {
        try {
            localStorage.setItem(consentKey, value);
        } catch (error) {
            // Continue without persistent storage.
        }
    }

    function startAnalytics() {
        if (analyticsStarted) return;
        analyticsStarted = true;

        window["ga-disable-" + measurementId] = false;

        window.dataLayer = window.dataLayer || [];

        window.gtag = function () {
            window.dataLayer.push(arguments);
        };

        window.gtag("consent", "default", {
            analytics_storage: "granted",
            ad_storage: "denied",
            ad_user_data: "denied",
            ad_personalization: "denied"
        });

        window.gtag("js", new Date());

        window.gtag("config", measurementId, {
            allow_google_signals: false,
            allow_ad_personalization_signals: false
        });

        var script = document.createElement("script");

        script.async = true;
        script.src =
            "https://www.googletagmanager.com/gtag/js?id=" +
            encodeURIComponent(measurementId);

        document.head.appendChild(script);
    }

    function stopAnalytics() {
        window["ga-disable-" + measurementId] = true;

        if (typeof window.gtag === "function") {
            window.gtag("consent", "update", {
                analytics_storage: "denied",
                ad_storage: "denied",
                ad_user_data: "denied",
                ad_personalization: "denied"
            });
        }

        // Remove accessible Google Analytics cookies
        // belonging to this website.
        document.cookie.split(";").forEach(function (cookie) {
            var name = cookie.split("=")[0].trim();

            if (name === "_ga" || name.indexOf("_ga_") === 0) {
                document.cookie =
                    name + "=; Max-Age=0; path=/";

                document.cookie =
                    name + "=; Max-Age=0; path=/; domain=" +
                    location.hostname;

                document.cookie =
                    name + "=; Max-Age=0; path=/Worldpulse/";
            }
        });
    }

    function chooseConsent(value) {
        saveConsent(value);

        if (value === "accepted") {
            if (analyticsStarted) {
                window.location.reload();
                return;
            }

            startAnalytics();
        } else {
            stopAnalytics();
        }

        var banner = document.getElementById(
            "wp-consent-banner"
        );

        if (banner) {
            banner.hidden = true;
        }
    }

    window.worldPulsePrivacySettings = function () {
        var banner = document.getElementById(
            "wp-consent-banner"
        );

        if (banner) {
            banner.hidden = false;
        }
    };

    if (getConsent() === "accepted") {
        startAnalytics();
    } else {
        window["ga-disable-" + measurementId] = true;
    }

    document.addEventListener("DOMContentLoaded", function () {
        var banner = document.getElementById(
            "wp-consent-banner"
        );

        var accept = document.getElementById(
            "wp-consent-accept"
        );

        var decline = document.getElementById(
            "wp-consent-decline"
        );

        if (accept) {
            accept.addEventListener("click", function () {
                chooseConsent("accepted");
            });
        }

        if (decline) {
            decline.addEventListener("click", function () {
                chooseConsent("declined");
            });
        }

        if (banner && !getConsent()) {
            banner.hidden = false;
        }
    });
})();
</script>

<style>
#wp-consent-banner[hidden] {
    display: none !important;
}

#wp-consent-banner {
    position: fixed;
    bottom: 18px;
    left: 18px;
    right: 18px;
    max-width: 760px;
    margin: auto;
    padding: 22px;
    background: #ffffff;
    color: #172033;
    border: 1px solid #dce2ea;
    border-radius: 14px;
    box-shadow: 0 8px 35px rgba(0,0,0,0.22);
    z-index: 99999;
    font-family: Arial, sans-serif;
    text-align: left;
}

#wp-consent-banner h2 {
    margin: 0 0 10px;
    font-size: 20px;
    color: #172033;
}

#wp-consent-banner p {
    font-size: 14px;
    line-height: 1.6;
    margin: 8px 0 14px;
    color: #475569;
}

#wp-consent-banner a {
    color: #1d4ed8;
}

.wp-consent-buttons {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
}

.wp-consent-buttons button {
    flex: 1;
    padding: 11px 18px;
    border: 1px solid #1d4ed8;
    border-radius: 8px;
    background: #1d4ed8;
    color: #ffffff;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
}

.wp-privacy-button {
    background: transparent;
    border: 0;
    color: inherit;
    cursor: pointer;
    text-decoration: underline;
    font: inherit;
    padding: 0;
}

@media (max-width: 600px) {
    #wp-consent-banner {
        bottom: 10px;
        left: 10px;
        right: 10px;
        padding: 16px;
    }
}
</style>
'''.replace('__GA_ID__', GA_MEASUREMENT_ID)


def consent_banner(prefix):
    return f'''
    <section id="wp-consent-banner"
             aria-label="Analytics privacy preferences"
             hidden>

        <h2>Your privacy matters</h2>

        <p>
            WorldPulse uses optional Google Analytics cookies
            to understand website traffic and improve the
            reading experience. You can accept or decline
            analytics tracking. Your choice will not affect
            access to news.
            Read our
            <a href="{prefix}privacy.html">Privacy Policy</a>.
        </p>

        <div class="wp-consent-buttons">
            <button id="wp-consent-accept" type="button">
                Accept analytics
            </button>

            <button id="wp-consent-decline" type="button">
                Decline analytics
            </button>
        </div>
    </section>
    '''


ANALYTICS_PRIVACY_NOTICE = '''
<section>
    <h2>Website analytics and cookies</h2>

    <p>
        WorldPulse uses Google Analytics 4 to understand
        website traffic, page views, visitor engagement
        and general website performance.
    </p>

    <p>
        Google Analytics may process information about
        your device, browser, approximate location,
        referral source and interactions with the website.
    </p>

    <p>
        Analytics is optional and is activated only after
        you accept analytics tracking through our consent
        interface. Advertising personalization is disabled
        in our analytics configuration.
    </p>

    <p>
        You can decline analytics or withdraw your consent
        at any time using the Privacy settings link
        available in the website footer.
    </p>

    <p>
        For information about Google's data processing,
        visit
        <a href="https://policies.google.com/privacy"
           rel="noopener noreferrer">
            Google's Privacy Policy
        </a>.
    </p>
</section>
'''


# ============================================================
# SECURITY AND HTML UTILITIES
# ============================================================

def e(value):
    return html.escape(str(value), quote=True)


def valid_url(value):
    try:
        p = urlsplit(value)

        return (
            p.scheme == 'https'
            and bool(p.hostname)
            and not p.username
            and not p.password
        )

    except ValueError:
        return False


# ============================================================
# RSS FEED PARSING
# ============================================================

def parse_feed(blob, category, source):

    if (
        b'<!DOCTYPE' in blob.upper()
        or b'<!ENTITY' in blob.upper()
    ):
        raise ValueError('DTD forbidden')

    rows = []

    for item in ET.fromstring(blob).findall('./channel/item'):

        title = ' '.join(
            (item.findtext('title') or '').split()
        )

        link = (item.findtext('link') or '').strip()

        try:
            date = email.utils.parsedate_to_datetime(
                item.findtext('pubDate') or ''
            )

            if date.tzinfo is None:
                date = date.replace(tzinfo=UTC)

        except (ValueError, TypeError, OverflowError):
            continue

        if title and valid_url(link):

            rows.append({
                'title': title,
                'link': link,
                'category': category,
                'source': source,
                'date': date.astimezone(UTC).isoformat()
            })

    return rows


# ============================================================
# FETCH NEWS
# ============================================================

def fetch(feed):

    category, source, url = feed

    try:

        request = urllib.request.Request(
            url,
            headers={
                'User-Agent': 'WorldPulse/2.0 RSS reader'
            }
        )

        with urllib.request.urlopen(
            request,
            timeout=25
        ) as response:

            blob = response.read(4_000_001)

        if len(blob) > 4_000_000:
            raise ValueError('Feed too large')

        return parse_feed(blob, category, source)

    except Exception as exc:

        print(
            f'Feed unavailable: {source}/{category}: '
            f'{type(exc).__name__}'
        )

        return []


# ============================================================
# SELECT 20 RECENT NEWS STORIES
# ============================================================

def select(rows, now):

    seen = set()
    out = []

    for row in sorted(
        rows,
        key=lambda r: r['date'],
        reverse=True
    ):

        age = now - dt.datetime.fromisoformat(
            row['date']
        )

        p = urlsplit(row['link'])

        key = urlunsplit((
            p.scheme,
            p.netloc,
            p.path,
            '',
            ''
        ))

        title = re.sub(
            r'[^\w]',
            '',
            row['title'].casefold()
        )

        if (
            not -dt.timedelta(minutes=10)
            <= age
            <= dt.timedelta(hours=48)
            or key in seen
            or title in seen
        ):
            continue

        seen.update((key, title))
        out.append(row)

        if len(out) == 20:
            break

    return out


# ============================================================
# FILE WRITING
# ============================================================

def write(path, text):

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    path.write_text(
        text,
        encoding='utf-8'
    )


# ============================================================
# COMMON WEBSITE PAGE TEMPLATE
# ============================================================

def page(
    title,
    body,
    relative='',
    description='WorldPulse: sourced news and science explainers.'
):

    prefix = '../' * relative.count('/')

    return f'''<!doctype html>
<html lang="en">

<head>

    <meta charset="utf-8">

    <meta name="viewport"
          content="width=device-width,initial-scale=1">

    {GOOGLE_ANALYTICS}

    <title>{e(title)} | WorldPulse</title>

    <meta name="description"
          content="{e(description)}">

    <link rel="canonical"
          href="{e(BASE + relative)}">

    <meta property="og:title"
          content="{e(title)} | WorldPulse">

    <meta property="og:description"
          content="{e(description)}">

    <link rel="stylesheet"
          href="{prefix}assets/style.css">

    <script defer
            src="{prefix}assets/app.js"></script>

</head>

<body>

    <a class="skip" href="#main">
        Skip to content
    </a>

    <header>

        <div class="top">

            <span>INDEPENDENT NEWS DIGEST</span>

            <button id="theme"
                    type="button"
                    aria-label="Toggle dark mode">
                ◐ Theme
            </button>

        </div>

        <a class="brand"
           href="{prefix}index.html">
            WORLD<span>PULSE</span>
        </a>

        <p>Beyond headlines. Understand the world.</p>

        <nav>

            <a href="{prefix}index.html">Latest</a>

            <a href="{prefix}archive.html">Archive</a>

            <a href="{prefix}explained.html">Explained</a>

            <a href="{prefix}editorial.html">
                Editorial policy
            </a>

        </nav>

    </header>

    <main id="main">

        {body}

    </main>

    <footer>

        <strong>WorldPulse</strong>

        <p>
            Source-linked news • No fabricated reporting
        </p>

        <a href="{prefix}about.html">About</a>

        ·

        <a href="{prefix}privacy.html">Privacy</a>

        ·

        <a href="{prefix}contact.html">Contact</a>

        ·

        <button type="button"
                class="wp-privacy-button"
                onclick="worldPulsePrivacySettings()">
            Privacy settings
        </button>

    </footer>

    {consent_banner(prefix)}

</body>

</html>'''


# ============================================================
# NEWS CARDS
# ============================================================

def cards(rows):

    return ''.join(

        f'''
        <article data-category="{e(r["category"])}">

            <div class="art {e(r["category"].lower())}"
                 aria-hidden="true">

                <span>{e(r["category"])}</span>

            </div>

            <div class="inside">

                <small>
                    {e(r["category"])} / {e(r["source"])}
                </small>

                <h2>

                    <a href="{e(r["link"])}"
                       rel="noopener noreferrer">

                        {e(r["title"])}

                    </a>

                </h2>

                <time datetime="{e(r["date"])}">

                    {e(dt.datetime.fromisoformat(
                        r["date"]
                    ).astimezone(IST).strftime(
                        "%d %b · %H:%M IST"
                    ))}

                </time>

                <div class="actions">

                    <a href="{e(r["link"])}"
                       rel="noopener noreferrer">
                        Original report →
                    </a>

                    <button class="share"
                            data-url="{e(r["link"])}">
                        Share
                    </button>

                </div>

            </div>

        </article>
        '''

        for r in rows

    )


# ============================================================
# DAILY NEWS EDITION
# ============================================================

def edition(rows, day):

    cats = sorted({
        r['category'] for r in rows
    })

    options = ''.join(
        f'<option>{e(c)}</option>'
        for c in cats
    )

    return f'''

    <section class="intro">

        <small>
            DAILY BRIEFING / {e(day)}
        </small>

        <h1>The world, in focus.</h1>

        <p>
            {len(rows)} recent stories from named publishers.
            Read the original reporting for full details.
        </p>

    </section>

    <div class="filters">

        <label>

            Search headlines

            <input id="search"
                   type="search"
                   placeholder="Search news">

        </label>

        <label>

            Category

            <select id="category">

                <option value="">All topics</option>

                {options}

            </select>

        </label>

    </div>

    <p id="count" aria-live="polite"></p>

    <section class="grid" id="stories">

        {cards(rows)}

    </section>

    <p id="empty" hidden>No matching stories.</p>

    '''


# ============================================================
# BUILD COMPLETE WEBSITE
# ============================================================

def build(rows, now, docs):

    if not rows:

        raise ValueError(
            'No recent news; refusing to replace previous edition'
        )

    day = now.astimezone(IST).date().isoformat()


    # --------------------------------------------------------
    # Homepage
    # --------------------------------------------------------

    write(
        docs / 'index.html',
        page(
            'Daily briefing',
            edition(rows, day)
        )
    )


    # --------------------------------------------------------
    # Daily edition
    # --------------------------------------------------------

    write(
        docs / 'editions' / f'{day}.html',
        page(
            day,
            edition(rows, day),
            f'editions/{day}.html'
        )
    )


    # --------------------------------------------------------
    # News archive
    # --------------------------------------------------------

    dates = sorted(
        (docs / 'editions').glob('*.html'),
        reverse=True
    )

    archive_links = ''.join(

        f'<p><a href="editions/{e(p.name)}">'
        f'{e(p.stem)} →</a></p>'

        for p in dates

    )

    archive_body = (
        '<h1>Daily editions</h1>'
        '<div class="archive">'
        + archive_links
        + '</div>'
    )

    write(
        docs / 'archive.html',
        page(
            'Archive',
            archive_body,
            'archive.html'
        )
    )


    # --------------------------------------------------------
    # Static content pages
    # --------------------------------------------------------

    for name in (
        'about',
        'privacy',
        'contact',
        'editorial',
        'explained'
    ):

        body = (
            ROOT / 'content' / f'{name}.html'
        ).read_text(
            encoding='utf-8'
        )

        if name == 'privacy':

            body += ANALYTICS_PRIVACY_NOTICE

        write(
            docs / f'{name}.html',
            page(
                name.title(),
                body,
                f'{name}.html'
            )
        )


    # --------------------------------------------------------
    # Copy CSS and JavaScript assets
    # --------------------------------------------------------

    for name in ('style.css', 'app.js'):

        write(
            docs / 'assets' / name,

            (ROOT / 'assets' / name).read_text(
                encoding='utf-8'
            )
        )


    # --------------------------------------------------------
    # GitHub Pages configuration
    # --------------------------------------------------------

    write(
        docs / '.nojekyll',
        ''
    )


    # --------------------------------------------------------
    # Google Search Console verification
    # --------------------------------------------------------

    verification_name = (
        'googlec546b9ac8cd81742.html'
    )

    verification_file = ROOT / verification_name

    if verification_file.is_file():

        write(
            docs / verification_name,

            verification_file.read_text(
                encoding='utf-8'
            )
        )

        print('Google verification file copied.')


    # --------------------------------------------------------
    # XML sitemap
    # --------------------------------------------------------

    paths = [
        '',
        'archive.html',
        'explained.html',
        'about.html',
        'editorial.html',
        'privacy.html',
        'contact.html'
    ]

    paths += [
        'editions/' + p.name
        for p in dates
    ]

    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + ''.join(
            f'<url><loc>{e(BASE + p)}</loc></url>'
            for p in paths
        )
        + '</urlset>'
    )

    write(
        docs / 'sitemap.xml',
        sitemap
    )


    # --------------------------------------------------------
    # Robots.txt
    # --------------------------------------------------------

    write(
        docs / 'robots.txt',

        f'User-agent: *\n'
        f'Allow: /\n'
        f'Sitemap: {BASE}sitemap.xml\n'
    )

    print(f'Sitemap generated with {len(paths)} URLs.')

    print(
        f'Google Analytics configured: {GA_MEASUREMENT_ID}'
    )


# ============================================================
# MAIN EXECUTION
# ============================================================

def main():

    print('=' * 55)
    print('WorldPulse Daily News Publisher')
    print('=' * 55)

    print('Fetching latest news from RSS feeds...')

    with cf.ThreadPoolExecutor(max_workers=7) as pool:

        rows = [
            r
            for batch in pool.map(fetch, FEEDS)
            for r in batch
        ]

    print(f'Total news items collected: {len(rows)}')

    now = dt.datetime.now(UTC)

    chosen = select(rows, now)

    print(f'Recent stories selected: {len(chosen)}')

    build(
        chosen,
        now,
        ROOT / 'docs'
    )

    print('=' * 55)
    print(f'Published {len(chosen)} stories')
    print('Website generation completed successfully.')
    print('=' * 55)


if __name__ == '__main__':
    main()
