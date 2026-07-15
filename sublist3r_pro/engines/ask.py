import re
from .base import enumratorBaseThreaded
from . import register


class AskEnum(enumratorBaseThreaded):
    def __init__(self, domain, subdomains_queue=None, verbose=False):
        super().__init__(domain, subdomains_queue, verbose)
        self.base_url = 'http://www.ask.com/web?q={query}&page={page_no}'
        self.engine_name = 'Ask'
        self.MAX_DOMAINS = 11
        self.MAX_PAGES = 0

    def extract_domains(self, resp):
        links_list = []
        link_regx = re.compile(r'<p class="web-result-url">(.*?)</p>')
        try:
            links = link_regx.findall(resp.text)
            for link in links:
                link = re.sub(r'<[^>]*>', '', link)
                link = re.sub(r'^https?://', '', link.lower()).strip().split('/')[0]
                if self.domain in link and link not in links_list and link:
                    links_list.append(link)
        except Exception:
            pass
        return links_list

    def generate_query(self):
        return self.base_url.format(
            query=f'site:{self.domain} -www.{self.domain}',
            page_no='1'
        )

    def get_page(self, page_no):
        return self.base_url.format(
            query=f'site:{self.domain} -www.{self.domain}',
            page_no=page_no
        )


register('ask', AskEnum)
