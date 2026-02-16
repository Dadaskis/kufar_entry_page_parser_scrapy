import scrapy

class KufarSpider(scrapy.Spider):
    BASE_URL = "https://www.kufar.by"

    USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:147.0) Gecko/20100101 Firefox/147.0"
    
    COMMON_HEADERS = {
        "User-Agent": USER_AGENT,
        "Origin": BASE_URL,
        "Referer": f"{BASE_URL}/",
        "Priority": "u=4",
        "Host": "api.kufar.by",
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Content-type": "application/json",
        "g-recaptcha-response": "",
        "X-App-Name": "Web Kufar",
        "X-Pulse-Environment-Id": "6bc55ac4-4edd-4d5e-8f24-f188ac377de7",
        "X-Rudder-Anonymous-Id": "6bc55ac4-4edd-4d5e-8f24-f188ac377de7",
        "X-App-Request-Source": "ad_view",
        "Connection": "keep-alive",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
        "TE": "trailers"
    }

    name = "kufar"

    async def start(self):
        url = "https://www.kufar.by/l"

        self.token = getattr(self, "token", None)
        if self.token is None:
            raise Exception("No token provided! Use 'scrapy crawl kufar -a token=...'")

        yield scrapy.Request(url, self.parse)

    def parse(self, response):
        for section in response.css("section"):

            item_id = section.css('a[class*="styles_wrapper__"]::attr(href)').extract_first()
            if item_id:
                item_id = item_id.split("/")[-1]
                item_id = item_id.split("?")[0]

            item = {
                "price" : section.css('p[class*="styles_price__"] span::text').extract_first(),
                "title" : section.css('h3[class*="styles_title__"]::text').extract_first(),
                "region" : section.css('p[class*="styles_region__"]::text').extract_first(),
                "url" : section.css('a[class*="styles_wrapper__"]::attr(href)').extract_first(),
                "item_id" : item_id
            }

            yield scrapy.Request(
                url=item['url'],
                callback=self.parse_description,
                meta={'item': item}
            )
    
    def parse_description(self, response):
        item = response.meta['item']
        item['description'] = response.css('div[itemprop="description"]::text').extract_first()
        item_id = item["item_id"]
        # yield item

        yield scrapy.Request(
            url=f"https://api.kufar.by/search-api/v2/item/{item_id}/phone",
            callback=self.parse_phone,
            meta={'item': item},
            headers={'Authorization': self.token, **self.COMMON_HEADERS},
            priority=10
        )
    
    def parse_phone(self, response):
        item = response.meta['item']
        item_id = item["item_id"]
        
        yield scrapy.Request(
            url=f"https://api.kufar.by/search-api/v2/item/{item_id}/phone",
            method='OPTIONS',
            headers=self.COMMON_HEADERS,
            callback=self.after_phone_option,
            meta={"item": item},
            priority=5
        )
    
    def after_phone_option(self, response):
        item = response.meta['item']
        item_id = item["item_id"]

        yield scrapy.Request(
            url=f"https://statpoints.kufar.by/v1/statpoints/increment?ad={item_id}&statpoint=phoneview",
            method='PUT',
            headers=self.COMMON_HEADERS,
            callback=self.after_statpoint_put,
            meta={"item": item},
            priority=5
        )
    
    def after_statpoint_put(self, response):
        item = response.meta['item']
        item_id = item["item_id"]

        yield scrapy.Request(
            url=f"https://statpoints.kufar.by/v1/statpoints/increment?ad={item_id}&statpoint=phoneview",
            method='OPTIONS',
            headers=self.COMMON_HEADERS,
            callback=self.after_statpoint_option,
            meta={"item": item},
            priority=5,
            dont_filter=True
        )

    def after_statpoint_option(self, response):
        item = response.meta['item']

        yield scrapy.Request(
            url="https://cre-api.kufar.by/fb-event-broker/v1/event",
            method='OPTIONS',
            headers=self.COMMON_HEADERS,
            callback=self.after_cre_option,
            meta={"item": item},
            priority=5,
            dont_filter=True
        )

    def after_cre_option(self, response):
        item = response.meta['item']
        item_id = item["item_id"]

        yield scrapy.FormRequest(
            url="https://cre-api.kufar.by/fb-event-broker/v1/event",
            method='POST',
            headers=self.COMMON_HEADERS,
            callback=self.after_cre_post,
            meta={"item": item},
            priority=5,
            formdata={
                "event_name": "Generalist_call_click",
                "event_id": "7535499026424987",
                "action_source": "website",
                "event_source_url": f"https://www.kufar.by/item/{item_id}?searchId=4e6e01c4-ef44-462e-b1f0-eda88e65fc5d&r_block=Previously%20Viewed"
            },
            dont_filter=True
        )
    
    def after_cre_post(self, response):
        item = response.meta['item']
        item_id = item["item_id"]

        yield scrapy.Request(
            url=f"https://api.kufar.by/search-api/v2/item/{item_id}/phone",
            callback=self.parse_phone_result,
            meta={'item': item},
            headers={'Authorization': self.token, **self.COMMON_HEADERS},
            dont_filter=True,
            priority=0
        )

    def parse_phone_result(self, response):
        item = response.meta['item']
        
        data = response.json()
        if data.get('phone'):
            item['phone'] = data['phone']
        else:
            item['phone'] = "Error"
        
        yield item