import scrapy
import yaml
from scrapy.spiders import CrawlSpider, Rule
from scrapy.linkextractors import LinkExtractor
from itemadapter import ItemAdapter

class GenericSpider(CrawlSpider):
    name = "generic_crawler"

    def __init__(self, *args, **kwargs):
        super(GenericSpider, self).__init__(*args, **kwargs)
        with open("sites_config.yaml", "r") as f:
            config = yaml.safe_load(f)
        self.website_configs = {site['name']: site for site in config['websites']}

    def start_requests(self):
        for site_name, config in self.website_configs.items():
            self.logger.info(f"Starting crawl for: {site_name}")
            for url in config['start_urls']:
                yield scrapy.Request(url, self.parse_site, cb_kwargs={'site_config': config})

    def parse_site(self, response, site_config):
        # Update the spider's rules based on the current site config
        self.allowed_domains = [url.split('/')[2] for url in site_config['start_urls']]
        self.max_depth = site_config['crawl_depth']

        # Extract data
        item = {}
        extract_rules = site_config['extract_rules']

        item['url'] = response.url
        item['title'] = response.css(extract_rules.get('title')).get()
        item['publish_date'] = response.css(extract_rules.get('publish_date')).get()
        item['author'] = response.css(extract_rules.get('author')).get()

        raw_html_selector = extract_rules.get('raw_html')
        item['raw_html'] = response.css(raw_html_selector).get() if raw_html_selector else None

        clean_text_selector = extract_rules.get('clean_text')
        item['clean_text'] = "".join(response.css(clean_text_selector + ' ::text').getall()).strip() if clean_text_selector else None

        yield item

        # Follow links dynamically based on config
        follow_rules = site_config['follow_rules']
        for rule in follow_rules:
            links = response.css(rule).getall()
            for link in links:
                yield response.follow(link, self.parse_site, cb_kwargs={'site_config': site_config})