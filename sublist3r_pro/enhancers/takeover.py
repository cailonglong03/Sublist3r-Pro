"""Subdomain takeover detection by inspecting CNAME records.

Checks if a subdomain's CNAME points to an unclaimed cloud service.
"""

from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List

from ..models import SubdomainResult

# Known cloud services vulnerable to subdomain takeover
TAKEOVER_SERVICES = {
    '.cloudfront.net': 'AWS CloudFront (unclaimed)',
    '.s3.amazonaws.com': 'AWS S3 (unclaimed)',
    '.s3-website.': 'AWS S3 Website (unclaimed)',
    '.elasticbeanstalk.com': 'AWS Elastic Beanstalk (unclaimed)',
    '.trafficmanager.net': 'Azure Traffic Manager (unclaimed)',
    '.azurewebsites.net': 'Azure App Service (unclaimed)',
    '.azureedge.net': 'Azure CDN (unclaimed)',
    '.cloudapp.net': 'Azure Cloud Service (unclaimed)',
    '.azure-api.net': 'Azure API Service (unclaimed)',
    '.zendesk.com': 'Zendesk (unclaimed)',
    '.github.io': 'GitHub Pages (unclaimed)',
    '.herokuapp.com': 'Heroku (unclaimed)',
    '.firebaseio.com': 'Firebase (unclaimed)',
    '.firebaseapp.com': 'Firebase App (unclaimed)',
    '.netlify.app': 'Netlify (unclaimed)',
    '.netlify.com': 'Netlify (unclaimed)',
    '.pantheonsite.io': 'Pantheon (unclaimed)',
    '.fastly.net': 'Fastly (unclaimed)',
    '.ghost.io': 'Ghost (unclaimed)',
    '.myshopify.com': 'Shopify (unclaimed)',
    '.statuspage.io': 'StatusPage (unclaimed)',
    '.helpscout.net': 'HelpScout (unclaimed)',
    '.freshdesk.com': 'Freshdesk (unclaimed)',
    '.unbouncepages.com': 'Unbounce (unclaimed)',
    '.cargocollective.com': 'Cargo (unclaimed)',
    '.surge.sh': 'Surge (unclaimed)',
    '.aftership.com': 'AfterShip (unclaimed)',
    '.tumblr.com': 'Tumblr (unclaimed)',
    '.wordpress.com': 'WordPress (unclaimed)',
    '.teamwork.com': 'TeamWork (unclaimed)',
    '.readme.io': 'ReadMe (unclaimed)',
    '.pingdom.com': 'Pingdom (unclaimed)',
    '.growingio.com': 'GrowingIO (unclaimed)',
}


def _check_single(result: SubdomainResult) -> SubdomainResult:
    """Check if a subdomain has a takeover-vulnerable CNAME."""
    for cname in result.cname:
        cname_lower = cname.lower()
        for pattern, service in TAKEOVER_SERVICES.items():
            if pattern in cname_lower:
                result.takeover_vulnerable = True
                return result
    return result


def check_takeover(results: List[SubdomainResult]) -> List[SubdomainResult]:
    """Check all subdomains for potential takeover vulnerabilities."""
    with ThreadPoolExecutor(max_workers=20) as executor:
        futures = {executor.submit(_check_single, r): i for i, r in enumerate(results)}
        for future in as_completed(futures):
            idx = futures[future]
            try:
                results[idx] = future.result()
            except Exception:
                pass
    return results
