# Kufar Entry Page Parser (Scrapy Implementation)

I developed this web scraper as a Scrapy-based successor to my original "kufar_entry_page_parser" project, which used requests and BeautifulSoup. While the original version was functional, I rebuilt it using the Scrapy framework to show off capabilities of this framework.

## How It Works

My parser navigates through Kufar.by's listing pages, extracts advertisement data, and then performs a series of API requests to retrieve seller phone numbers. The scraping process follows this workflow:

1. Fetches the main listing page at `https://www.kufar.by/l`
2. Extracts basic ad information (price, title, region, URL, and item ID) from each section
3. Visits individual ad pages to collect descriptions
4. Executes a multi-step API interaction to obtain phone numbers.

## Technical Implementation

The spider (`kufar_spider.py`) implements a complex sequence of requests that mimics real user behavior, including:

- Custom headers that replicate a legitimate browser (Firefox 147.0 on Windows)
- API endpoint interactions with proper authentication tokens
- OPTIONS method calls for CORS compliance
- Statpoint tracking PUT requests
- Facebook event broker communications

## Known Issue: Account Ban Risk

Despite my efforts to implement responsible scraping practices, this implementation carries a significant risk of getting user accounts banned. In fact, my own account was banned while developing and testing this parser.

The ban risk stems from several factors:

- One of the requests to an API endpoint require an authentication token, linking scraping activity directly to the user account
- Even with delays, the automated nature of the requests may trigger rate-limiting or bot detection mechanisms

## Project Structure

The repository follows standard Scrapy project organization:

```
kufar_entry_page_parser_scrapy/
├── kufar_entry_page_parser_scrapy/      # Main module
│   ├── spiders/                         # Spider implementations
│   │   └── kufar_spider.py              # Core scraping logic
│   ├── items.py                         # Data models (default)
│   ├── middlewares.py                   # Scrapy middleware (default)
│   ├── pipelines.py                     # Item processing (default)
│   └── settings.py                      # Project configuration (default)
└── scrapy.cfg                           # Scrapy deployment config (default)
```

## Usage

To run the spider, you need to provide an authorization token:

```bash
scrapy crawl kufar -a token="your_auth_token_here"
```
*Make sure to write your token in quotes because otherwise it'll be broken due to a space symbol between "Bearer" and your auth ID.*

## Getting a Token

- You go to any store item where you'd be able to click the "Call"/"Позвонить" button.
<p align="center">
    <img src="images/example0.jpg" width="300" alt="Nice image over here...">
</p>

- You click that button.
- You'll see the following window:

<p align="center">
    <img src="images/example1.jpg" width="300" alt="Nice image over here...">
</p>

- Press F12 to open up web-developer toolkit.
- Go to "Networking".
- Find a request that states "GET api.kufar.by phone"
- Click it
- On the right, look for the headers, scroll to "Authorization" value
- Right click it, copy value

<p align="center">
    <img src="images/example2.jpg" width="640" alt="Nice image over here...">
</p>

- Congratulations, you now have a token.

## Warning

This tool is for educational purposes only. Using it against Kufar.by's terms of service may result in account suspension or permanent ban. I recommend obtaining proper authorization before scraping and implementing more sophisticated anti-detection measures if you choose to use this code.

## License

MIT License, happiness to everyone!