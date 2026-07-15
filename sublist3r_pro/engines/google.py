import re
from .base import enumratorBaseThreaded
from . import register


class GoogleEnum(enumratorBaseThreaded):
    def __init__(self, domain, subdomains_queue=None, verbose=False):
        super().__init__(domain, subdomains_queue, verbose)
        self.base_url = 'https://google.com/search?q={query}&start={page_no}'
        self.engine_name = 'Google'
        self.MAX_DOMAINS = 11
        self.MAX_PAGES = 200
        self.sleep_time = 5

    def extract_domains(self, resp):
        links_list = []
        link_regx = re.compile(r'<cite[^>]*>(.*?)</cite>')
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
            page_no=self.page_no
        ) if hasattr(self, 'page_no') else self.base_url.format(
            query=f'site:{self.domain} -www.{self.domain}',
            page_no='0'
        )

    def get_page(self, page_no):
        return self.base_url.format(
            query=f'site:{self.domain} -www.{self.domain}',
            page_no=(page_no - 1) * 10
        )

    def should_sleep(self):
        return self.sleep_time


register('google', GoogleEnum)
